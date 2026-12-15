# SM / 02 · Run the lab

Built by [Sahil Modan · @SahilModan333](https://github.com/SahilModan333) · [Setup](setup.md) · [Project home](../README.md)

Run all commands from the checkout in Ubuntu. On a new terminal use `cd ~/devops-homelab-wsl` if you followed the setup guide.

## Exercise A · Take the site offline

1. Open [Web reliability](http://127.0.0.1:3308/d/home-lab) and [Prometheus alerts](http://127.0.0.1:9098/alerts) in separate tabs. Keep the dashboard open because the launch page itself will go offline.
2. Run `bash lab drill`. It verifies a good HTTP check, stops the sample Nginx service, waits for SiteDown to fire, restarts Nginx and waits for the alert to disappear.
3. During the outage, open [Prometheus queries](http://127.0.0.1:9098/query). Run each expression separately.

```promql
up{job="site"}
```

```promql
probe_success{job="site"}
```

Expect **1** for the first and **0** for the second during failure. Prometheus can still collect a response from Blackbox Exporter while Nginx is offline. The rule must stay true for 15 seconds after detection. Five-second scrape and evaluation intervals add delay. Alerts stay local.

4. Run `bash lab logs --tail 15 site` and `bash lab verify`. The one-hour availability stat stays below 100% until failed samples leave that window. The successful-response graph deliberately has a gap for failed probes.

## Exercise B · Lose the observer

```bash
bash lab stop probe
curl -I http://127.0.0.1:8188/
```

The site should still return 200. After about 25 seconds look for ProbeUnavailable. Restore the probe even if you end the exercise early.

```bash
bash lab start probe
bash lab verify
```

## Exercise C · Interpret resources

Compare `free -h`, `df -h /` and `docker stats --no-stream` with [WSL & Docker](http://127.0.0.1:3308/d/lab-resources). Host metrics cover the Linux VM, including other workloads. The dashboard filters container series to the sm-wsl project. Container CPU of 100% means one busy core. Memory working set excludes inactive file cache. WSL virtual disk capacity can exceed physical Windows free space.

## Operate and recover

| Situation | Action |
|---|---|
| Start or repair the stack | `bash lab up` then `bash lab verify` |
| Inspect all six services | `bash lab status` |
| Inspect an exporter | `bash lab logs --tail 30 cadvisor` |
| Exit a drill unexpectedly | `bash lab start site` then `bash lab verify` |
| Check rules after editing | `bash lab exec -T prometheus promtool check config /etc/prometheus/prometheus.yml` then `bash lab restart prometheus` |
| End a session | `bash lab down` removes lab containers and network while preserving data |
| Return later | Open Ubuntu, enter the project directory and run `bash lab up` |
| Update the checkout | `git pull --ff-only`, then `bash lab up` and `bash lab restart prometheus grafana` |

**Troubleshooting**

- Permission denied on docker.sock means the current Linux session lacks daemon access. Recheck group membership with `id`. Do not make the socket world-writable.
- If a port is busy, inspect `ss -lnt` and `docker ps`. The lab uses 8188, 3308 and 9098 on loopback. Resolve the conflict before starting.
- If dashboards stay empty, check [scrape targets](http://127.0.0.1:9098/targets), then `bash lab logs --tail 40 prometheus grafana`. After container replacement, wait a minute for older rate series to expire.
- If Ubuntu can reach the site with curl but Windows cannot, check WSL localhost forwarding and your device policy. Keep the ports on loopback.
- Prometheus keeps roughly seven days or 1 GB of samples, whichever limit comes first. Sleep and stopped periods create gaps. Named volumes survive shutdown and are not backups.
