# Home lab server

Backend app for the home server management. New features will be coming up as needs will grow

## Prerequisites

- uv
- Python 3.12

## Commands

Run the app

```bash
uv run homelab-server
```

Synchronise the project environment and development dependencies

```bash
uv sync
```

Check lint rules

```bash
uv run ruff check .
```

Check formatting

```bash
uv run ruff format --check .
```

Run tests

```bash
uv run pytest
```

## Troubleshooting

### Logging

The logging level can be configured by setting the `HOMELAB_LOG_LEVEL` environment variable. The default level is INFO. To show warnings and errors only, run `HOMELAB_LOG_LEVEL=WARNING uv run homelab-server`.

### Zed editor

If Basedpyright reports an unresolved import in Zed but `uv run pytest` passes, select the project’s `.venv/bin/python` interpreter.

Instructions:

1. Open Zed’s command palette: ⌘⇧P.
2. Run `toolchain: select`.
3. Select `.venv/bin/python` from this project

## Current limitations

### macOS memory observability

The CLI reports physical memory and disk swap through `psutil`.
Future work includes reporting the RAM occupied by the compressor and using a native macOS signal to report memory pressure.

- Run `sysctl vm.swapusage` to verify disk swap usage.
- Run `vm_stat` and multiply **Pages occupied by compressor** by the page size in the header to get the compressor’s RAM usage in bytes.
- Open **Activity Monitor → Memory** to check memory pressure. Compression can be present while the pressure graph is green.

Available memory alone cannot tell you whether an AI model will fit.
