# IT 123 — Week 13 Laboratory Report

## Virtualization and Cloud Computing

**Date:** 12 December 2026

**Scope:** Existing Ubuntu Server VM in VirtualBox and one new Ubuntu VM in AWS EC2.
**Submission status:** Lab work verified; Moodle submission remains for the student.

### Task 1 — Local VirtualBox VM

I reused the `ubuntu_server` VM from earlier labs. VirtualBox 7.2.16 is installed; the VM boots Ubuntu Server 26.04.1 LTS from its virtual disk, and its installer ISO is ejected.

| Setting | Verified value |
| --- | --- |
| Guest OS | Ubuntu Server 26.04.1 LTS, 64-bit |
| RAM / CPU | 2,048 MB / 2 virtual CPUs |
| Storage | 25 GiB dynamically allocated VDI; about 6 GiB occupied by the base disk on the host |
| Network | Adapter 1 NAT; guest address `10.0.2.15/24` on `enp0s3` |

Steps followed to verify the existing machine:

1. Opened VirtualBox and checked the VM settings: operating system, memory, processors, storage, and NAT adapter.
2. Started the VM. Its first boot showed a CPU soft-lockup warning, so I reset the guest once. It then reached the Ubuntu login prompt.
3. Signed in and checked the hostname (`it123`) and OS version.
4. Ran `ping -c 2 1.1.1.1`: **2 received, 0% packet loss**.
5. Ran `getent hosts example.com`: DNS returned an address.
6. Created `~/week13/local.txt` and read back `Week13-local-test`.
7. Checked the web service installed in an earlier lab: `curl http://127.0.0.1/` returned **HTTP 200**. I then signed out and left the local VM running at its login prompt.

If rebuilding this VM from scratch, the sequence is: install VirtualBox; choose **New** and Ubuntu (64-bit); allocate 2 GB RAM and two CPUs; create a dynamic 25 GiB VDI; attach an Ubuntu Server ISO; install Ubuntu; eject the ISO; reboot. This rebuild was **not** performed in Week 13.

Evidence: [VirtualBox setup screen](../evidence/virtualbox-manager-settings.png), [login and OS](../evidence/vm-console-verified.png), [network and file test](../evidence/vm-operations.png), [DNS and web test](../evidence/vm-dns-app.png), [VirtualBox settings text](../evidence/virtualbox-settings.txt).

### Task 2 — AWS account and cloud VM

The AWS account was created during this lab with the student completing the password, identity, and payment verification steps. AWS Settings showed the **Free plan**, **$0 due**, **$100 credits remaining**, and a plan end date of **12 June 2027** at the time of inspection. Free plan usage consumes credits; the account was not upgraded to a paid plan. [AWS explains the Free plan limits](https://docs.aws.amazon.com/us_en/awsaccountbilling/latest/aboutv2/free-tier-plans.html).

I inspected the signed-in EC2, S3, and Aurora and RDS consoles. S3 is object storage and RDS is a managed relational database service; neither extra service was deployed. The RDS dashboard showed **0 DB instances** in the selected region.

Cloud VM deployment, step by step:

1. In **EC2 → Launch instance**, named the VM `Week13-Ubuntu` and selected **Asia Pacific (Sydney), `ap-southeast-2`**.
2. Chose the **Canonical Ubuntu Server 26.04 LTS** image, `t3.micro` (2 vCPUs, 1 GiB RAM), and an **8 GiB gp3** root disk. The console marked the image and instance type Free Tier eligible. The VM received a public IPv4 address for browser SSH. No IAM role or default AWS service access was added.
3. Used **EC2 Instance Connect** with temporary managed SSH keys, so no long-lived key pair was created. The only inbound rule is **SSH/TCP 22** from AWS's `com.amazonaws.ap-southeast-2.ec2-instance-connect` managed prefix list (`pl-0e1bc5673b8a57acc`). HTTP and HTTPS inbound rules were not opened. [AWS describes this prefix-list requirement](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-connect-prerequisites.html).
4. The first launch attempt failed because the quick wizard treated the prefix-list name as a malformed CIDR. That attempt created a security group but **no VM**. I added the prefix list through the full security-group rule editor, verified the single SSH rule, and retried. The second attempt succeeded.
5. The new instance `i-0beaa2fe5e31b3cad` reached **Running**. AWS reported **System, Instance, and EBS status checks passed**.
6. Connected as `ubuntu` in the EC2 Instance Connect browser terminal. Created `~/week13/cloud.txt` and read back `Week13-cloud-test`.
7. Created a small `index.html`, ran Python's HTTP server on **127.0.0.1:8000** for a local test, received **HTTP/1.0 200 OK**, and stopped the test server. The page was not made public.
8. Opened the **Monitoring** tab and inspected the CPU, network, and CPU-credit chart panels. The instance was very new, so the charts did not yet show a meaningful time series. Detailed monitoring remained disabled.
9. Gracefully **stopped** the instance after collecting the evidence to reduce compute credit use. AWS showed the final state **Stopped**. The 8 GiB EBS disk remains attached and may continue using credits while stopped.

Evidence: [successful launch](../evidence/aws-launch-success.jpg), [restricted SSH rule](../evidence/aws-ssh-rule.jpg), [instance overview](../evidence/aws-instance-status.jpg), [passed health checks](../evidence/aws-health-checks.jpg), [file command output](../evidence/aws-terminal-file.jpg), [local web test](../evidence/aws-terminal-app.jpg), [monitoring](../evidence/aws-monitoring.jpg), [S3](../evidence/aws-s3-dashboard.jpg), [RDS](../evidence/aws-rds-dashboard.jpg), [stopped state](../evidence/aws-instance-stopped.jpg).

### Task 3 — Local VM compared with cloud VM

| Factor | VirtualBox on this laptop | AWS EC2 |
| --- | --- | --- |
| Setup and control | I manage the VM settings, virtual disk, ISO, and host hardware. | AWS provisions the VM, network, and disk through its console. |
| Availability | Guest runs only when the laptop and VirtualBox are running. | Instance can remain available independently while it is running. |
| Networking | NAT provides outbound internet; the local console works offline. | Browser SSH needs internet, a public IP, and the narrow security-group rule. |
| Recovery | VDI and snapshots are stored on the laptop. | EBS volume and optional snapshots remain in the AWS account. |
| Cost | Uses existing host memory, disk, electricity, and time. | Compute, EBS, public IP, and traffic consume Free plan credits; paid-plan billing rules differ. |

**When to use each:** VirtualBox fits offline practice, OS installation, and snapshots on a personal machine. EC2 fits a service that must remain available while the laptop is off, shared remote access, and cloud operations. The cloud option requires careful network access and credit monitoring.

### Final status

- [x] Existing Ubuntu VirtualBox VM verified with settings, login, internet, DNS, file, and web checks.
- [x] AWS Free account and EC2, S3, RDS dashboards inspected.
- [x] Ubuntu EC2 VM launched; SSH, file, local web, and health checks verified.
- [x] Screenshots and comparison included in the local report package.
- [ ] Moodle submission by the student.

**Git:** The completed Week 13 report and evidence were prepared for the course GitHub repository. The commit and push are recorded in the repository history.
