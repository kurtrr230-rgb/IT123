# IT 123 - Week 10 Ubuntu firewall and VPN lab

The supplied Week 10 guide is written for Windows. At the student's request, this lab was performed on the existing `ubuntu_server` VM using **UFW** for firewall rules and **WireGuard** for a local VPN demonstration.

Read [lab_notes.md](lab_notes.md) for the steps, results, and limits. The [PDF report](report/IT123_Week10_Ubuntu_Firewall_VPN_Lab.pdf) is the submission copy.

| Folder | Contents |
|---|---|
| `scripts/` | Reproducible test script; creates and cleans up a dedicated network inside the VM |
| `evidence/` | Command output, before/after UFW rules, and final service checks |
| `screenshots/` | Actual VM console captures of rules, allowed/blocked traffic, VPN status, and cleanup |
| `report/` | Brief PDF lab report |

The VM's original firewall rules and Week 7 services were preserved. The test VPN was local to the VM and has been removed after verification. WireGuard tools remain installed. No VPN private keys, passwords, or VM disk images are committed.
