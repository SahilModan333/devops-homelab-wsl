# SM / 01 · Set up Ubuntu on WSL 2

Built by [Sahil Modan · @SahilModan333](https://github.com/SahilModan333) · [Project home](../README.md)

The commands below use Windows PowerShell for WSL management and Ubuntu Bash for everything inside Linux. No inbound firewall changes, router login or cloud account are needed.

## 1. Check Windows

In **PowerShell** run

```powershell
wsl --list --verbose
```

Look for Ubuntu with version **2**. If Ubuntu already exists, open it from the Start menu. On the tested machine the exact command was `wsl -d Ubuntu-22.04`. Substitute your installed name. Keep this terminal open while using the lab.

On a fresh PC, enabling WSL may require an administrator. If Windows is managed, ask the owner to enable WSL 2 and install Ubuntu. If authorized, run the following from elevated PowerShell, reboot if prompted and finish creating the Ubuntu user.

```powershell
wsl --install -d Ubuntu-24.04
```

See [Microsoft's WSL installation guide](https://learn.microsoft.com/windows/wsl/install). Ubuntu sudo and Windows administrator rights are separate.

## 2. Check the Linux tools

In **Ubuntu** run

```bash
git --version
docker version
docker compose version
docker info --format '{{.CgroupVersion}}'
test -S /run/containerd/containerd.sock && echo 'containerd socket found'
command -v curl python3 openssl
```

Expect Docker client and server versions, Compose with support for host cgroup namespaces, cgroup version 2 and a local containerd socket. This design uses Docker Engine inside Ubuntu. A remote daemon or Docker Desktop integration can report a different VM. Use a dedicated native Ubuntu environment for this walkthrough.

**If the checks pass, skip to step 4.** The lab needs no sudo on an already configured account with Docker access.

## 3. Install missing tools on a fresh Ubuntu instance

These steps require Linux sudo access. Don't mix Ubuntu Docker packages with an existing Docker CE installation. For an existing engine, keep its package source and consult the [Docker Engine guide](https://docs.docker.com/engine/install/ubuntu/).

```bash
sudo apt update
sudo apt install -y git curl python3 openssl docker.io docker-compose-v2
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
```

Docker group membership grants root-level control over this Linux system. Use a trusted account on a personal lab machine. If systemd is unavailable, use `sudo service docker start` and repeat that command after future WSL cold starts. Open a new Ubuntu session or run `newgrp docker` to apply the group change. Repeat step 2. If a package is unavailable, check Ubuntu's updates and universe repositories or follow the complete Docker Engine installation guide on a fresh instance.

## 4. Clone and launch

Use the Linux home directory. This preserves Unix permissions and avoids Windows line-ending issues.

```bash
cd ~
git clone https://github.com/SahilModan333/devops-homelab-wsl.git
cd devops-homelab-wsl
bash lab up
bash lab status
bash lab verify
```

The first run downloads the six images and creates two volumes. The launcher generates a local Grafana admin password in `~/.config/sm-wsl/password`. Viewing the dashboard needs no login. The password initializes a new Grafana volume only. Don't publish Compose configuration output or environment dumps.

## 5. Open the lab

Open [the site](http://127.0.0.1:8188/) in your Windows browser. Select **Web reliability** and look for UP and 200. Select **WSL & Docker** and look for six containers and two exporters. If you see a blank graph on startup, allow at least two scrapes for rates.

[Run the incident exercises →](operations.md)
