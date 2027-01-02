# zwi

Zip with ignore — a cross-platform CLI tool that creates zip archives from a directory while respecting `.gitignore` rules. The `.git` directory is always excluded.

## Blood experiment

The [Blood port](blood/main.blood) lives alongside the Rust implementation described below.
The [experimental workflow](https://github.com/curtisalexander/zwi/actions/workflows/blood.yml?query=branch%3Aexperiment%2Fblood)
builds wheels for Linux x86-64 and ARM64, macOS 15+ ARM64 and Windows x86-64.
Download the matching `blood-wheel-*` artifact from a successful job and unzip it.
From the extracted directory, try it without replacing an installed Rust `zwi`:

```sh
uvx --no-index --find-links . --from zwi==0.3.0.dev2 zwi --help
```

To install instead, run `uv tool install --no-index --find-links . zwi==0.3.0.dev2`.
The wheel installs the native `zwi` command directly. Running it does not start Python.
`python -m zwi` remains available. Linux builds target Ubuntu 24.04's glibc environment.

The port walks directories serially, skips symlinks and writes to a temporary file beside
the destination. It replaces the destination only after the ZIP is complete. Files over
1 MiB or half the configured memory budget stream in 256 KiB chunks using zlib. Smaller
files use Blood's parallel DEFLATE encoder. `--threads` limits files per batch, and half
of `--memory-limit` is reserved for compressed output. The ZIP directory, path names and
compression scratch space cost additional memory. Use Rust for live progress reporting.

To build locally on Linux or macOS, install [Blood 0.0.30](https://github.com/anomalyco/blood/releases/tag/v0.0.30), Clang, uv and zlib headers (`zlib1g-dev` on Ubuntu, included in the macOS SDK).
Windows CI statically links vcpkg's `zlib:x64-windows-static-md`.

```sh
cd blood
blood check && blood lint && blood test
BLOOD_CPU=generic blood build -o zwi
ZWI_BLOOD_BINARY="$PWD/zwi" uv build --wheel --out-dir dist .
uvx --offline --from "$PWD"/dist/zwi-0.3.0.dev2-*.whl zwi --version
ZWI_BIN="$PWD/zwi" cargo test --test integration
```

Only the last command needs Rust. It runs the same integration suite used for the Rust binary.

## Features

- Respects `.gitignore` rules automatically
- Always excludes `.git` directory
- Supports custom ignore files via `--ignore-file`
- Live file, byte, throughput, elapsed-time, and ETA status
- Parallel file discovery and compression
- Cross-platform (Linux, macOS, Windows)
- Installable via `uv` — no Rust toolchain required

## Installation

### With `uv` (recommended)

Install as a tool:

```bash
uv tool install zwi \
  --no-index \
  --find-links https://github.com/curtisalexander/zwi/releases/expanded_assets/v0.3.0
```

Or run directly without installing:

```bash
uvx --no-index --from zwi \
  --find-links https://github.com/curtisalexander/zwi/releases/expanded_assets/v0.3.0 \
  zwi .
```

Or install into a virtual environment:

```bash
uv pip install zwi \
  --no-index \
  --find-links https://github.com/curtisalexander/zwi/releases/expanded_assets/v0.3.0
```

### From source

```bash
cargo install --path .
```

## Usage

```
zwi [OPTIONS] <DIRECTORY>
```

### Arguments

- `<DIRECTORY>` — Directory to zip

### Options

- `-o, --output <PATH>` — Output zip file path (default: `<directory-name>.zip`)
- `-i, --ignore-file <PATH>` — Path to a custom ignore file (instead of `.gitignore`)
- `-j, --threads <COUNT>` — Files to compress concurrently (default: up to 8 logical CPUs)
- `--compression-level <1-9>` — Deflate level; 1 is fastest, 9 is smallest (default: 6)
- `--memory-limit <MIB>` — Maximum memory for parallel buffers (default: 256)
- `-q, --quiet` — Suppress status and summary output
- `-h, --help` — Print help
- `-V, --version` — Print version

### Examples

Zip the current directory:

```bash
zwi .
```

Zip a specific directory with a custom output name:

```bash
zwi my-project -o archive.zip
```

Use a custom ignore file:

```bash
zwi my-project --ignore-file .myignore
```

## Performance

`zwi` discovers files in parallel, then uses a bounded producer/consumer pipeline
to compress files concurrently. Files up to 64 MiB can enter the parallel lane,
but active and queued buffers share a global 256 MiB memory budget. Larger files,
or files that cannot fit a smaller configured budget, stream directly into the
archive with constant memory. Use `--memory-limit` and `--threads` to tune memory
and CPU usage, or `--compression-level 1` when throughput matters more than
archive size.

## Releasing

Releases are triggered by version tags. After the version is updated consistently
in `Cargo.toml`, `pyproject.toml`, `python/zwi/__init__.py`, and this README, commit
and push the change, then create and push the matching tag:

```bash
git tag v0.3.0
git push origin v0.3.0
```

GitHub Actions verifies that the tag matches `Cargo.toml`, builds all platform
wheels, and publishes the GitHub release.

## License

MIT
