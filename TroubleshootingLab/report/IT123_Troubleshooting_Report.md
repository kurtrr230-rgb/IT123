# IT 123 Troubleshooting Lab Report

**Date:** 12 December 2026

**Environment:** Existing Ubuntu Server 26.04.1 LTS VM (`ubuntu_server`) in VirtualBox, accessed through its existing local SSH port. The exercise used a new test app in `/home/kadmin/it123-troubleshooting/`; the VM's existing network and web services were not changed.

## Issue and expected behavior

I simulated an application startup failure by starting a small Python HTTP app before creating its required `message.txt` file. The app should have served a plain-text health message on `127.0.0.1:8765`. Instead, the process exited and the endpoint refused connections.

## Diagnosis

1. Created `app.py`, which reads `message.txt` at startup and serves its contents over HTTP.
2. Started it with `nohup python3 -u app.py >app.log 2>&1 </dev/null &` while `message.txt` was absent.
3. Used **`curl -i --max-time 3 http://127.0.0.1:8765/`** to test the endpoint. It failed with `curl: (7) Failed to connect`.
4. Used **`ss -ltn '( sport = :8765 )'`** to inspect listening TCP ports. It showed the header only: nothing was listening on port 8765.
5. Read **`app.log`**. Its traceback ended in `FileNotFoundError` for `/home/kadmin/it123-troubleshooting/message.txt`. That identified the cause.

![Before fix: curl failure, no listening port, and missing-file traceback](../evidence/before-fix.png)

## Fix and verification

1. Created the required file with `printf 'IT 123 troubleshooting service healthy\n' > message.txt`.
2. Restarted the test app with `nohup python3 -u app.py >app.log 2>&1 </dev/null &`.
3. Repeated **`curl`**. It returned `HTTP/1.0 200 OK` and `IT 123 troubleshooting service healthy`.
4. Repeated **`ss`**. It showed `LISTEN` at `127.0.0.1:8765`; a process check showed `python3 -u app.py` running.
5. Restored the VM's normal console login screen. A final `curl` and `ss` check still passed after that.

![After fix: HTTP 200, health message, listening port, and running process](../evidence/after-fix.png)

## Results

| Check | Before fix | After fix |
| --- | --- | --- |
| `curl` HTTP request | Connection refused, exit code 7 | HTTP 200 and expected health message |
| `ss` listening-port check | No listener on port 8765 | Listener on `127.0.0.1:8765` |
| Application log | `FileNotFoundError` for `message.txt` | App launched and served the request |

**Conclusion:** The missing startup file caused the crash. Adding it resolved the issue. The corrected test app remains running on the VM's loopback address; no external port was opened.

**Evidence note:** The screenshots are genuine VirtualBox captures of the Ubuntu console. The saved SSH command results were displayed on the guest console for the before and after captures.
