# Install Yakad Sync

```bash
npm install @yakad/sync
```

The package installs the `yakad-sync` binary.

```bash
yakad-sync -r https://github.com/username/template-repo.git
yakad-sync -r https://github.com/username/template-repo.git -t ./my-project -v
```

## Options

| Option | Purpose |
| --- | --- |
| `-r, --repo <url>` | Git repository URL (required) |
| `-t, --target <dir>` | Target directory, default current directory |
| `-v, --verbose` | Print copied files |

## How it works

1. Clone the repository to `.cache/template-repo`, or `git pull` if that cache already exists
2. Read `.syncignore` from the target directory when the file exists
3. Copy files recursively
4. Skip `.git`
5. Skip paths that match `.syncignore`
6. Skip a file when the destination exists and the contents are identical

Programmatic exports: `syncFiles`, `FileSyncer`, `SyncIgnore`.
