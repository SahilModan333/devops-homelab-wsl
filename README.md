# DevOps Home Lab on WSL 2

**SM** &nbsp; / &nbsp; Built by [Sahil Modan · @SahilModan333](https://github.com/SahilModan333) &nbsp; · &nbsp; [Setup guide](docs/setup.md) &nbsp; · &nbsp; [Incident exercises](docs/operations.md) &nbsp; · &nbsp; [Ask a question](https://github.com/SahilModan333/devops-homelab-wsl/issues)

**Can a monitoring target be up while the website is down?** Run a real outage on your own laptop and watch two Prometheus signals disagree. Six Docker services, two provisioned Grafana dashboards and a Bash recovery drill make the difference visible.

![SM launch page with shortcuts to Grafana and Prometheus](docs/images/start.png)

## 01 / Start in Ubuntu

You need Ubuntu on WSL 2 with a working native Docker Engine, Compose v2, cgroup v2, Git, curl, OpenSSL and Python 3. **First time using WSL?** Follow [the Windows and Ubuntu setup steps](docs/setup.md) first.

Run in Ubuntu Bash. Keep the terminal open while working.

```bash
cd ~
git clone https://github.com/SahilModan333/devops-homelab-wsl.git
cd devops-homelab-wsl
bash lab up
bash lab status
bash lab verify
```

Wait for **All 19 Grafana panels returned data**. The first run needs internet access for image downloads. Initial Grafana provisioning and rate calculations take time.

| Open in your Windows browser | What to look for |
|---|---|
| [Launch page](http://127.0.0.1:8188/) | The Nginx site you will take offline |
| [Web reliability](http://127.0.0.1:3308/d/home-lab) | HTTP status, availability and response time |
| [WSL and Docker](http://127.0.0.1:3308/d/lab-resources) | CPU, RAM, disk, network and six lab containers |
| [Prometheus alerts](http://127.0.0.1:9098/alerts) | SiteDown and ProbeUnavailable |
| [Scrape targets](http://127.0.0.1:9098/targets) | Whether each metrics endpoint responds |

These links open your own machine after startup. The screenshots show a real run in Ubuntu 22.04 on WSL 2.

## 02 / Follow a measurement

```mermaid
flowchart LR
  G[Grafana] -->|queries| P[Prometheus]
  P -->|scrapes| N[Node Exporter]
  P -->|scrapes| C[cAdvisor]
  P -->|requests probe| B[Blackbox Exporter]
  B -->|HTTP GET| S[Nginx launch page]
  P -->|evaluates| A[Local alert rules]
```

Node Exporter reads the Linux VM. cAdvisor reads Docker resource counters. Prometheus stores the lab container series and evaluates the rules every five seconds. Grafana loads its data source and dashboards from versioned files.

![Grafana with six lab containers, two exporters and WSL resource charts](docs/images/resources.png)

## 03 / Break the site and verify recovery

Keep the reliability dashboard and alerts page open. Run this from the repository directory.

```bash
bash lab drill
```

The script stops only this project's Nginx service. It waits for a firing alert, starts the site and checks that the alert clears. If interrupted, use `bash lab up` to restore the stack.

| Elapsed in the verified run | Observation |
|---|---|
| 00 s | Probe healthy. Drill stopped Nginx. |
| 25 s | SiteDown firing. Drill restarted Nginx. |
| 40 s | HTTP probe successful and alert cleared. |

![Recovered service with HTTP 200 and a visible dip in rolling availability](docs/images/recovery.png)

The **76.9%** in this capture includes the intentional failure in a short sample history. A green **UP** means the last probe succeeded. The availability percentage averages all observed probes in the selected window.

[Try the opposite failure](docs/operations.md#exercise-b--lose-the-observer) by stopping the probe while the website stays online.

## 04 / Stop and resume

```bash
bash lab down
# Later, in the same directory
bash lab up
bash lab verify
```

Stopping preserves the Grafana and Prometheus volumes. To inspect the scripts, start with [lab](lab), [verify](verify), [drill](drill) and [the Compose stack](compose.yaml). See [operations and troubleshooting](docs/operations.md) for the individual recovery commands.

## Local access and trust

Only the site, Grafana and Prometheus publish ports, all on IPv4 loopback. Grafana grants anonymous viewer access locally. cAdvisor needs access to Docker and containerd sockets. Read-only socket mounts still permit API calls. Run this project on a trusted personal lab engine. Do not expose it to the internet or mount production sockets. No external notification service is configured.

---

**SM · Sahil Modan** &nbsp; / &nbsp; [Explore my projects](https://github.com/SahilModan333?tab=repositories) &nbsp; · &nbsp; [Get in touch on GitHub](https://github.com/SahilModan333/devops-homelab-wsl/issues/new)
