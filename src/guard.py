"""macOS single-worker supervisor. Own jobs only. Observes the physical footprint
(including compressed memory), available RAM, VM pressure, swap and other Blender jobs.
It never touches another application, counterpart task, or user's GUI process.
"""
import os,sys,subprocess,ctypes as c,signal,fcntl,time,re,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
G=2**30
MIN_START=16.45
HEADROOM=6.85
CAP=10.9
MAX_SWAP_GROWTH=.20
STOP_EXIT=75
lib=c.CDLL('/usr/lib/libproc.dylib')
kernel=c.CDLL('/usr/lib/libSystem.B.dylib')
def capture(cmd):
    return subprocess.check_output(cmd,text=True,timeout=3)
def sysn(name,typ=c.c_int):
    item=typ(); size=c.c_size_t(c.sizeof(item))
    if kernel.sysctlbyname(name.encode(),c.byref(item),c.byref(size),None,0)!=0:raise OSError(name)
    return item
def usage(pid):
    arr=(c.c_uint64*128)()
    if lib.proc_pid_rusage(pid,4,c.byref(arr))!=0:return None
    return arr[8]/G,arr[9]/G,arr[30]/G
def pids():
    # Query by name, no inspection of command lines belonging to other tasks.
    a=(c.c_int*8192)()
    n=lib.proc_listpids(1,0,c.byref(a),c.sizeof(a))//4
    if n<1 or n>=len(a):raise OSError('process table')
    buf=c.create_string_buffer(1024);out=[]
    for i in a[:n]:
        if i>1 and lib.proc_name(i,buf,1023)>0 and buf.value.lower() in (b'blender',b'blender-launcher'):out.append(i)
    return out
def memory():
    # Darwin HOST_VM_INFO64, counts are 32-bit for the first four fields.
    vm=(c.c_uint32*128)();cnt=c.c_uint32(128)
    if kernel.host_statistics64(kernel.mach_host_self(),4,vm,c.byref(cnt))!=0:raise OSError('vm statistics')
    free=vm[0]*os.sysconf('SC_PAGE_SIZE')/G;inactive=vm[2]*os.sysconf('SC_PAGE_SIZE')/G
    if not 0<=free+inactive<=33:raise OSError('unexpected counters')
    pressure=sysn('kern.memorystatus_vm_pressure_level').value
    swap=sysn('vm.swapusage',c.c_uint64*4)[2]/G
    return (free+min(10.,inactive*.82),free,inactive,pressure,swap)
def check(exclude=None,light=False,minimum=MIN_START,small_job=False):
    available,free,inactive,pressure,swap=memory()
    b=[p for p in pids() if p!=exclude]
    desc=f'usable {available:.2f} GiB | free {free:.2f} | inactive {inactive:.2f} | swap {swap:.2f} | VM level {pressure} | other Blender {b}'
    if b and not light:return 'Another Blender is running: '+desc
    # The final reads of a 24 GiB PNG sequence leave clean pages on the
    # inactive list. For small CPU jobs count those only if backed by files.
    free_floor=.38 if small_job else .55 if light else 2.25
    if small_job and inactive>9 and free<free_floor and pressure==1:
        report=capture(['/usr/bin/vm_stat'])
        pages=re.search(r'File-backed pages:\s+(\d+)',report)
        if pages and int(pages[1])*os.sysconf('SC_PAGE_SIZE')/G>11:free_floor=.11
    if pressure!=1 or available<(6.0 if light else minimum) or free<free_floor:return 'Insufficient initial headroom: '+desc
    if shutil.disk_usage(ROOT).free<18*G:return 'Insufficient storage'
    print('Guard |',desc,flush=True)
    return None
def own_stop(child):
    if child.poll() is None:
        try:
            child.terminate()
            child.wait(timeout=1.3)
        except subprocess.TimeoutExpired:
            child.kill();child.wait()
        except ProcessLookupError:pass
def launch(args):
    folder=ROOT/'build/logs';folder.mkdir(exist_ok=True,parents=True)
    with open(folder/'render.lock','a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            print('Guard | A campus process already holds the project lock',flush=True);return STOP_EXIT
        light=args[0:1] in (['--inspect'],['--score'])
        existing=set(pids()) if light else set()
        # Separate passes have different budgets. A low-cost assembly or finish
        # job does not need enough room for the complete Cycles device pipeline.
        finishing='src/finish.py' in args
        is_light_prep='src/audit_scene.py' in args or args[:1]==['--prep'] or ('src/assemble.py' in args and '--view' not in args)
        # The checker, editor and optional static CPU map need a smaller working set.
        # A nearly full file cache after reading the PNG sequence need not block those.
        map_job='src/atlas_render.py' in args and os.environ.get('CAMPUS_CPU')=='1'
        compact_finish=finishing and '--gpu' not in args and 'Fast' in args and 'checks/orthographic' in args
        small_job=is_light_prep or map_job or compact_finish
        need=9.9 if map_job or compact_finish else 8.3 if is_light_prep else 15.65 if finishing else MIN_START
        why=check(light=light,minimum=need,small_job=small_job)
        # Metal frees the previous command buffers asynchronously after exit.
        # A normal system can briefly be below the preflight reserve between passes.
        # Wait without a child; pressure, swap growth or another Blender ends the job.
        if why and why.startswith('Insufficient initial headroom') and ('--plates' in args or finishing):
            until=time.monotonic()+55
            initial=memory()[-1]
            while why and why.startswith('Insufficient initial headroom') and time.monotonic()<until:
                sm=memory()
                if sm[3]!=1 or sm[4]-initial>.04:break
                print('Guard | waiting for previous allocations to clear |',why,flush=True)
                time.sleep(2)
                why=check(light=light,minimum=need,small_job=small_job)
        if why:print('Guard | deferred |',why,flush=True);return STOP_EXIT
        if args==['--check']:return 0
        if args[0:1]==['--score']:
            cmd=['/usr/bin/nice','-n','17',sys.executable,'src/music.py']
        elif light:
            cmd=['/usr/bin/nice','-n','17','blender','-b','--factory-startup','-noaudio','-t','1','--python-exit-code','1','-P',({('footprints',):'src/measure.py',('rig',):'src/rig_check.py',('checkpoint',):'src/checkpoint.py',('layout',):'src/layout.py'}.get(tuple(args[1:2]),'src/detail_check.py')),'--',*args[1:]]
        elif args and args[0]=='--prep':
            cmd=[sys.executable,*args[1:]]
        elif args and args[0]=='--encode':
            cmd=['ffmpeg','-hide_banner','-nostdin','-threads','3','-filter_threads','2',*args[1:]]
        else:cmd=['blender','-b','--factory-startup','-noaudio','-t','5','--python-exit-code','1',*args]
        if len(cmd)<2:raise ValueError('missing command')
        base=memory();t0=time.monotonic()
        if usage(os.getpid()) is None:raise OSError('footprint unavailable')
        env=dict(os.environ,VECLIB_MAXIMUM_THREADS='2',OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2')
        if light:env.update(CAMPUS_CPU='1',CAMPUS_DETAIL='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1')
        child=subprocess.Popen(cmd,cwd=ROOT,env=env,pass_fds=(lock.fileno(),))
        peak=0;peakrss=0;minimum=base[0];last=0.;maxswap=0;other=0;missing=0
        def stop(*a):raise KeyboardInterrupt
        for sig in (signal.SIGTERM,signal.SIGHUP,signal.SIGINT):signal.signal(sig,stop)
        status=1
        try:
            while child.poll() is None:
                now=time.monotonic()
                u=usage(child.pid)
                if not u:missing+=1
                else:
                    missing=0;rss,foot,life=u;peakrss=max(peakrss,rss);peak=max(peak,foot,life)
                av,free,inactive,level,swap=memory()
                if u and os.environ.get('MEMTRACE'):print('trace %.3f %.2f %.2f %.2f %.2f'%(now-t0, *u, av), flush=True)
                minimum=min(minimum,av);maxswap=max(maxswap,swap-base[-1])
                if now-last>.4:
                    other=[p for p in pids() if p!=child.pid and p not in existing];last=now
                if other:why='Other Blender process detected'
                elif missing>3:why='Process statistics unavailable'
                elif level!=1:why='VM pressure warning'
                elif av<(4.7 if light else HEADROOM):why='RAM reserve threshold'
                elif peak>(1.32 if light else 5.5 if small_job else CAP) or peakrss>(1.64 if light else 5.95 if small_job else CAP+.75):why='Job footprint threshold'
                elif maxswap>(.064 if light else MAX_SWAP_GROWTH):why='Swap growth threshold'
                if why:
                    own_stop(child);status=STOP_EXIT
                    print('Guard | suspended own task |',why,flush=True);break
                try:child.wait(timeout=.16 if now-t0<8 else .32)
                except subprocess.TimeoutExpired:pass
            else:status=child.returncode
        except KeyboardInterrupt:
            status=130;why='interrupted'
        finally:
            own_stop(child)
            rec=dict(date=time.strftime('%F %T'),args=cmd[0:1]+args,pid=child.pid,seconds=round(time.monotonic()-t0,2),code=status,reason=why,
                peak_footprint_gib=round(peak,3),peak_rss_gib=round(peakrss,3),min_usable_gib=round(minimum,3),swap_growth_gib=round(maxswap,3))
            with open(folder/'resources.jsonl','a') as f:f.write(json.dumps(rec,ensure_ascii=False)+'\n')
            print('Guard | job peak %.2f GiB | RSS %.2f | min usable %.2f | swap delta %.3f | status %s'%(peak,peakrss,minimum,maxswap,status),flush=True)
        return status
if __name__=='__main__':sys.exit(launch(sys.argv[1:]))
