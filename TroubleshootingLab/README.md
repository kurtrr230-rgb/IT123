# IT 123 Troubleshooting Lab

The [PDF report](report/IT123_Troubleshooting_Report.pdf) is the submission copy. The [editable report](report/IT123_Troubleshooting_Report.md) contains the full procedure. Genuine VirtualBox screenshots are in [evidence](evidence/).

The exercise used the existing Ubuntu Server VM. A small test app was deliberately started without its required message file, causing a startup failure. The missing file was added, and the app passed HTTP and listening-port checks. The test app is bound to `127.0.0.1:8765`, so it is reachable only from inside the VM.
