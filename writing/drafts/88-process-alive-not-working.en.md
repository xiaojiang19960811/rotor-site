# Still Running Is Not Still Working

> Column: Lab Notes | Collection: AI Infrastructure | Source: wiki/bugs/Windows packaging network stalls for the desktop client (desensitized) | Status: Drafted · Coming soon

Conclusion first: when a build stalls — the process is still there, the log has stopped, CPU is at zero — that set of symptoms does not directly read as "it is stuck." On the same machine, in the same build pipeline, two stalls at the same step with identical symptoms had different root causes: one was a checksum file fetched directly, the other a child process inheriting the proxy. The first move after a stall is not to restart, but to sample: take CPU, target-file byte counts, and connection byte counts twice each. Zero change means stuck; still changing means slow. Tell them apart first, then act.

## The symptom: the process is there, nothing is moving

Building the Windows release package for the desktop client on native Windows produced no output for a long time, twice. Both times looked almost the same: the process tree was intact, CPU and disk were completely still, and the log had stopped at the same step. The shared premise was that the local build needed to reach overseas resources, and direct connections were unstable.

"The process is still there" is the most misleading signal. A process existing only proves it has not exited, not that it is making progress: it may be waiting on a response that will never come, or on a request hung behind a proxy. A log stopped at one step says just as little: logs only record what finished, not what is being waited on. Judging stuck versus slow cannot rest on a static snapshot; it needs the change between two samples.

## Sample first, then act

Both investigations used the same set of criteria, sampled before touching anything:

1. Compare the log file's last-write time with the current time, then compare the target directory's byte count again after a 10 to 15 second interval;
2. Take two CPU readings of the Node process on the build chain and compute the difference;
3. Sample the cumulative bytes received on the connection that is stuck;
4. Filter TCP connections by process and see whether the connection sits in Established, or in CloseWait on the local proxy port;
5. Use the process command line to locate which build step is stuck: downloading the runtime, installing dependencies, or packaging the target.

The point of these criteria is to separate two states: while the runtime-download step works, its child process keeps consuming a small amount of CPU, and the other processes sitting at zero CPU is normal waiting — not a reason to kill anything. Conversely, only when CPU, files, and connections all show no growth is it truly stuck. Sampling first has a second benefit: the sample itself is a locating clue. Stuck on an Established connection with no data, versus stuck on a CloseWait on the local proxy port, are two different directions to investigate.

## Stall one: the checksum file was not cached, and the direct fetch had no timeout

The first stall stopped the log right after a native module archive finished downloading. The whole process tree was still, and one connection to an overseas address sat in Established for a long time with no data. The root cause had two layers, both necessary.

First, the cache root used to download the runtime was the downloads folder under the build directory, not the system cache directory. The system cache already held the same version of the runtime installer, but the build would never hit it: different cache roots, no hit possible.

Second, even with an identically named installer already in the build cache, the download tool still fetches the checksum file first for verification; that file was not cached, so it went direct to the overseas address, the connection established and then never responded, and there was no default timeout. The installer itself could be reused, but the checksum file had to be fetched fresh every time — and that step was exactly what hung the build.

The fix was to set mirror variables before building, so both the installer and the checksum file go through a domestic mirror: the mirror address plus a version directory, with the version carrying no `v` prefix. After that, the stage passed normally.

The lesson at this layer: count the cache by what each build actually fetches, not by what sits on disk. An installer in the cache does not mean the build needs no network; as long as any file on the chain is uncached and has no timeout, the whole build can hang silently there.

## Stall two: the child process inherited the proxy

Past the first stall, the build stopped at the dependency-install step: the log ended on the package manager's install progress, every process was at zero CPU, and the only connection was a CloseWait on the local proxy port.

The root cause was in environment-variable filtering. The script that installs dependencies filters only a few variable classes when constructing the child process environment, and it kept `HTTP_PROXY` and `HTTPS_PROXY`. The child process inherited the proxy, its requests hung, and the whole picture was still processes with a CloseWait connection.

The fix was to not set those two proxy variables for the build. Direct connection to the package registry already worked on this machine, and the runtime no longer needed the proxy once it went through the mirror. With the proxy removed, the dependency-install step completed normally.

The boundary of that inference needs drawing: the proxy only does not belong in this build chain; it does not follow that no command on the machine may use a proxy, and the connectivity pre-check may still depend on it. Environment variables are scoped per process and per stage, not per machine: the proxy policy for the build stage and for the test stage can differ, and should be kept separate.

## Still receiving means still working

The same round of builds also held a counterexample: with the install counter stuck at 598/599, the local proxy connection's cumulative received bytes were still climbing from 62.6 MB to 67.9 MB. The original process finished installing dependencies 15 minutes later. A frozen counter does not mean no work: as long as the connection's received bytes keep rising, the download is still going, and the last stretch of a large package is especially slow. The test is still sampling: compare the same connection's byte count twice, and keep waiting while it is still receiving.

One line to close: when a build stalls, do not restart first — sample CPU, file growth, and connection bytes, and tell slow apart from stuck; the same symptoms need not share a root cause, and which cache entry is missing and which layer leaked the proxy should each be checked against the sample, not guessed from how long you waited.
