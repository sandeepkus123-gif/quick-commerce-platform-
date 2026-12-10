# Schedule Task 1 price refresh on Windows

The comparison guide mentions Windows Task Scheduler. This guide gives the exact task settings. Use a permitted HTTPS feed or a complete local JSON export in the importer's normalized format. The existing demo fixture is for a demo database only.

## Refresh command

Run from the backend directory. Replace the example path with the full path to your permitted, normalized JSON export. You can also pass the authorized HTTPS URL as the value of `--source`.

```powershell
Set-Location -LiteralPath 'C:\Users\admin\Desktop\quick-commerce-platform\backend'
& '.\venv\Scripts\python.exe' -B 'refresh_comparison_prices.py' --source 'C:\PriceFeeds\authorized-offers.json'
```

The script requires exactly one of `--source` or `--demo`. Use `--source` for the scheduled real refresh. The backend working directory lets the script load its existing `.env` configuration.

## Task Scheduler settings

In **Task Scheduler**, select **Create Task**. Choose an account that can read the project, its configuration and the feed file, and reach the database and any HTTPS feed.

| Setting | Value |
|---|---|
| Trigger | Daily, repeating every **15 minutes** for **1 day** as a starting point. Use a slower interval if the provider requires it. For a local export, align the trigger with when fresh exports arrive. |
| Action | Start a program |
| Program/script | `C:\Users\admin\Desktop\quick-commerce-platform\backend\venv\Scripts\python.exe` |
| Add arguments | `-B refresh_comparison_prices.py --source "C:\PriceFeeds\authorized-offers.json"` |
| Start in | `C:\Users\admin\Desktop\quick-commerce-platform\backend` |
| If the task is already running | Do not start a new instance |

## Verify and troubleshoot

1. Enable **All Tasks History**. When ready to refresh the configured database, right-click the task and select **Run**. Follow the run in **History** and check **Last Run Result** after it finishes. `0x0` means the script exited successfully.
2. Search for a product included in the feed on `/comparison` and confirm its platform offer shows the refreshed price and updated timestamp. A successful exit alone does not show whether the feed contained that product.
3. For a failure, check **History** for launch errors, then run the same PowerShell command with the same source and account to see the importer's output. A successful run prints `Refreshed <count> platform offers.` Check the interpreter path, **Start in**, source permissions or connectivity, the backend's `.env`, database connectivity, and whether each feed product matches exactly one active catalog entry. A file import must contain the full feed in one JSON object.
