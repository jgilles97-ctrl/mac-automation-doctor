# Did uninstalling a Mac app leave a LaunchAgent behind?

You’ve removed an app, but its name still shows up in a background job. First check what’s left. A settings file can stay on disk after the program it points to has gone.

## Check one job without installing anything

1. In Finder, choose **Go → Go to Folder**. Enter `~/Library/LaunchAgents`.
2. Look for the app or publisher name. If you find a likely `.plist` file, note its location. A filename alone can be misleading.
3. For a file you recognize, read its settings. In Terminal, type `plutil -p` followed by a space, drag the file into the window and press Return. The command prints the settings. Keep the output private. It can include account names, arguments and personal paths.
4. Check `Label` for the job name and `Program` for the executable. If there’s no `Program`, a conventional standalone job may use the first entry in `ProgramArguments`. A helper with `BundleProgram` needs the app’s own context.

Apple recommends using [the app’s own uninstaller](https://support.apple.com/en-us/102610) when one is available. If the app is already gone, check the publisher’s instructions for leftover helpers. Other apps may still use a shared helper.

## What a missing program looks like

Here’s a fictional example from a test of Mac Automation Doctor Free 1.0.3.

| Report field | Example |
| --- | --- |
| Job | `com.example.teacup.helper` |
| Settings file | `~/Library/LaunchAgents/com.example.teacup.helper.plist` |
| Program | `/Applications/Example Teacup.app/Contents/MacOS/helper` |
| Warning | `program_path_missing` |

In this example the file still contains a specific path, and the program wasn’t there at scan time. The result can’t tell you when the job last ran, whether the app moved, or whether deleting the file would be safe.

If you see `program_path_unverified`, the scan couldn’t establish the location. A bare command name can be valid even when Terminal and the background job use different search paths. [Check how the command is located](launchd-path-different-from-terminal.md).

## When a report helps

If you have several files to check, [run the Free edition](../README.md#download) on your own LaunchAgents. Open `report.md` for warnings. Search the `services` list in `report.json` to find a job even when it has no warnings. Check for an incomplete scan before treating an empty list as evidence.

If the job was installed for everyone, the relevant files may be in `/Library/LaunchAgents` or `/Library/LaunchDaemons`. You can inspect those folders yourself. The [$9 edition](https://cenluma.itch.io/mac-automation-doctor) includes both with the personal folder in one report. [See a sample](https://cenluma.com/mac-automation-doctor-report/).

Both editions leave job settings alone. Neither removes software or lists every kind of login item.

For more detail, Apple’s [launchd guide](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPSystemStartup/Chapters/CreatingLaunchdJobs.html) describes the folders. On your Mac, `man 5 launchd.plist` explains the keys for your installed version of macOS.

Cenluma makes both tools. AI assisted with this guide and the test example.
