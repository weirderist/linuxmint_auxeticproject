# deploy/ is obsolete (2026-12-05)

Everything here (systemd unit, crontab lines, analysis_job.sh) installed services on the dismantled Linux server. Do not use it.
On the ThinkPad, from any folder:

```
powershell -NoProfile -ExecutionPolicy Bypass -File D:\auxetic_project\scripts\windows\start_services.ps1
```

Add `-Stop` to stop the services. Kept until K approves removal.
