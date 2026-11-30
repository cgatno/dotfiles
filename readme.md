# dotfiles

A working macOS terminal setup, managed with [chezmoi](https://chezmoi.io).
Lean, fast, cohesive—built deliberately rather than accumulated.
Gruvbox throughout, JetBrains Mono everywhere.

![screenshot](assets/screenshot.png)

## Stack at a glance

| Layer       | Tool                                             | Why                                            |
| ----------- | ------------------------------------------------ | ---------------------------------------------- |
| Terminal    | [Ghostty](https://ghostty.org)                   | GPU-accelerated, native macOS, auto light/dark |
| Shell       | [fish](https://fishshell.com)                    | Sensible defaults, no config gymnastics        |
| Prompt      | [Starship](https://starship.rs)                  | Fast, declarative, themeable                   |
| Plugins     | [Fisher](https://github.com/jorgebucaran/fisher) | fish plugin manager                            |
| Multiplexer | [tmux](https://github.com/tmux/tmux)             | Sessions, splits, persistence                  |
| Editor      | [Neovim](https://neovim.io)                      | Hand-rolled lean config                        |
| GUI editor  | [Zed](https://zed.dev)                           | LSP + refactors when nvim is the wrong tool    |
| Dev tools   | [mise](https://mise.jdx.dev)                     | One tool to version Node, Python, Go, Rust, …  |
| History     | [Atuin](https://atuin.sh)                        | Searchable, syncable shell history             |

Modern CLI replacements wired in via fish + Fisher: `eza`, `zoxide`, `fzf`,
`bat`, `ripgrep`, `fd`, `git-delta`.

## Install

The same repo applies cleanly on both macOS and Linux/WSL—chezmoi
detects the OS and only runs the relevant bootstrap steps (Homebrew on
macOS, apt + mise on Linux), and skips macOS-only configs like Ghostty
elsewhere.

### macOS

Prerequisites:

- macOS
- Xcode Command Line Tools—`xcode-select --install`
- [Homebrew](https://brew.sh)—`/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"`

Install chezmoi with Homebrew, then apply:

```bash
brew install chezmoi
chezmoi init --apply cgatno
```

The apply:

1. Clones this repo into `~/.local/share/chezmoi`
2. Runs `brew bundle`—installs everything in [`Brewfile`](./Brewfile)
3. Applies the configs to your home directory
4. Installs the mise-managed runtimes, Neovim, and tree-sitter CLI
5. Bootstraps [Fisher](https://github.com/jorgebucaran/fisher) and syncs `fish_plugins`
6. Clones [TPM](https://github.com/tmux-plugins/tpm) and installs the tmux plugins from `.tmux.conf`

Steps 2, 4, 5, and 6 are handled by chezmoi
[`run_onchange_`](https://www.chezmoi.io/reference/source-state-attributes/#run-scripts)
scripts in [`.chezmoiscripts/`](./.chezmoiscripts)—each is hashed
against the file it depends on, so they re-run only when something
genuinely changes (e.g., a new package added to `Brewfile`, a new
plugin added to `fish_plugins`).

After applying, set fish as your login shell:

```bash
fish_shell="$(brew --prefix)/bin/fish"
grep -qxF "$fish_shell" /etc/shells || echo "$fish_shell" | sudo tee -a /etc/shells
chsh -s "$fish_shell"
```

### Linux / WSL

Prerequisites:

- A recent Debian/Ubuntu base with `sudo`, `curl`, and `git` (the bootstrap
  uses `apt`; package names target Ubuntu 24.04 / Debian 13 and newer)
- [mise](https://mise.jdx.dev)—`curl -fsSL https://mise.run | sh`
  (the bootstrap also searches `~/.local/bin` for it)

Then bootstrap chezmoi and apply:

```bash
sh -c "$(curl -fsLS get.chezmoi.io/lb)" -- init --apply cgatno
```

On Linux this:

1. Clones this repo into `~/.local/share/chezmoi`
2. Runs the apt bootstrap
   ([`run_onchange_before_install-packages-linux.sh.tmpl`](./.chezmoiscripts/run_onchange_before_install-packages-linux.sh.tmpl))—apt-installs
   `fish tmux fzf ripgrep bat fd-find zoxide eza git-delta
   pre-commit gh` plus native build dependencies for R, Erlang, and
   Treesitter; symlinks `bat`→`batcat` and `fd`→`fdfind` into `~/.local/bin`
3. Applies the configs (Ghostty is skipped—on WSL the terminal, e.g.
   Windows Terminal, lives outside this repo)
4. Installs all tools declared in the mise config, including Neovim,
   tree-sitter CLI, Starship, Atuin, gitleaks, and Coder
5. Bootstraps Fisher and syncs `fish_plugins`
6. Clones TPM and installs the tmux plugins

The first apply can take a while: R and some runtimes build from source.
Failed installation steps return an error and retry on the next `chezmoi apply`.
Authenticate GitHub once with `gh auth login`; the Linux Git config uses
that account for HTTPS credentials.

Then set fish as your login shell (apt installs it at `/usr/bin/fish`):

```bash
grep -qxF /usr/bin/fish /etc/shells || echo /usr/bin/fish | sudo tee -a /etc/shells
chsh -s /usr/bin/fish
```

> **Note on the JetBrains Mono Nerd Font:** the font cask is macOS-only.
> On WSL, install [JetBrainsMono Nerd Font](https://www.nerdfonts.com/)
> on the **Windows** side and point your terminal (e.g. Windows
> Terminal) at it so Starship's icons and powerline glyphs render.

If you'll be committing to this repo, enable the gitleaks pre-commit
hook:

```bash
cd ~/.local/share/chezmoi && pre-commit install
```

### Git email per machine

During `chezmoi init`, enter the Git email to use on this machine. Press
Enter to accept `hello@christiangaetano.com`, or enter a different address
(for example, `cgaetano@edisonscientific.com` on a work machine).
The answer is saved as `data.gitEmail` in the local chezmoi configuration;
subsequent runs reuse it without prompting.

On an existing installation, after pulling this change, initialize the
saved email before applying the Git config:

```bash
chezmoi init
chezmoi diff ~/.gitconfig
chezmoi apply ~/.gitconfig
```

To choose a different email later, run `chezmoi init --prompt`, then preview
and apply the Git config again. Repository-local Git email settings still
take precedence over this global default.

### Manual install (cherry-pick)

If you'd rather install only some pieces, skip the chezmoi one-liner
and install dependencies à la carte.

**macOS (Homebrew):**

```bash
# Core
brew install fish starship tmux mise atuin chezmoi
mise use -g neovim@0.11 tree-sitter@0.25

# Modern CLI replacements
brew install eza zoxide fzf bat ripgrep fd git-delta

# Pre-commit secret scanning
brew install gitleaks pre-commit

# Terminal & font
brew install --cask ghostty zed font-jetbrains-mono-nerd-font
```

**Linux / WSL (apt + mise):**

```bash
# Core + modern CLI replacements available in apt
sudo apt install fish tmux fzf ripgrep bat fd-find zoxide eza \
    git-delta pre-commit gh build-essential

# Ubuntu/Debian name these batcat / fdfind—expose the usual names
mkdir -p ~/.local/bin
ln -s "$(command -v batcat)" ~/.local/bin/bat
ln -s "$(command -v fdfind)" ~/.local/bin/fd

# Not in apt—install with mise (or each tool's official installer)
mise use -g starship atuin gitleaks neovim@0.11 tree-sitter@0.25
# Keep chezmoi managed by its standalone installer on Linux.
```

## Why these choices

### Terminal—Ghostty

Native macOS app, GPU-rendered, fast. The config auto-switches between
Gruvbox Light and Dark based on system appearance, and forwards
`ssh-terminfo` / `ssh-env` so remote sessions render correctly without
manually installing terminfo on every host.

### Shell—fish + Fisher

Fish provides autosuggestions, syntax highlighting, and abbreviations as
built-in features. Fisher manages the plugins that extend it:
`fzf.fish` for fuzzy keybindings, `autopair.fish` for bracket pairing,
`plugin-git` for git abbreviations, and `bass` for sourcing bash scripts
when needed.

### Prompt—Starship

A custom multi-segment prompt with the Gruvbox palette: OS icon →
username → directory → git branch & status → language version →
docker context → time. One config file, no shell coupling.

### Multiplexer—tmux

`Ctrl+Space` as prefix (closer to home row than the default `Ctrl+b`),
intuitive `|` and `-` splits that inherit cwd, 50k-line scrollback,
auto-restore via `tmux-resurrect` + `tmux-continuum`, and seamless
nvim ↔ tmux pane navigation via `vim-tmux-navigator`.

### Editor—Neovim

Hand-rolled config, bootstrapped with `lazy.nvim`. One file per plugin
under `lua/plugins/` so changes are surgical.

Compatibility policy: mise keeps Neovim on **0.11.x** and the tree-sitter
CLI on **0.25.x**, paired with nvim-treesitter's frozen `master` branch.
Treesitter loads eagerly as required by upstream. Moving to Neovim 0.12+
requires migrating to nvim-treesitter's rewritten `main` API and refreshing
the bootstrap lockfile together; `devupdate` preserves these version ranges.

- **Treesitter** for syntax (bash, fish, Lua, markdown, json, yaml,
  toml, vim, gitcommit, gitignore, …; others auto-install on first use)
- **Copilot** for inline ghost-text suggestions (Tab to accept)
- **fzf-lua** for files, grep, buffers, keymaps
- **Oil** for buffer-as-file-explorer (`-` to ascend a directory)
- **Gitsigns** for hunks in the sign column + actions
- **render-markdown** for in-buffer markdown rendering (headings, code
  blocks, bullets, checkboxes)
- **Lualine** for the status line, **Gruvbox** for the colors

`lazy-lock.json` carries the `create_` attribute, so chezmoi seeds it on
a fresh machine and then never touches it again—`lazy.nvim` owns the
file from that point on. Without this, every `:Lazy update` showed up as
drift in `chezmoi diff` forever. The committed pins are a *bootstrap*
baseline, not a mirror of what's installed; refresh them deliberately
when a plugin set is worth freezing:

```bash
chezmoi add --force ~/.config/nvim/lazy-lock.json   # --force strips create_
chezmoi chattr +create ~/.config/nvim/lazy-lock.json # put it back
```

(`chezmoi re-add` won't work here—it skips `create_` files by design.)

### GUI editor—Zed

The deliberate other half of the Neovim config. Neovim stays lean
because Zed covers what it skips: real LSP, project-wide rename,
multi-file refactors, and a debugger UI. Reaching for Zed is cheaper
than growing nvim a `mason` + `lspconfig` + `cmp` stack it only needs
occasionally.

Configured to match everything else rather than to be a second home:
Gruvbox Hard following system appearance, JetBrains Mono in the
terminal, panels docked right so the editing surface stays left-aligned
like a tmux pane. Copilot provides edit predictions—the same inline
completion model as nvim—with a local Ollama model parked in the config
as an offline alternative.

One caveat worth knowing: **Zed rewrites `settings.json` itself** when
you change settings through the UI, so it drifts from the source state
in a way the other configs here don't. After changing a setting in-app:

```bash
chezmoi re-add ~/.config/zed/settings.json
```

### Dev tools—mise

One tool, one TOML file, every language runtime. Replaces `nvm`,
`pyenv`, `rbenv`, `goenv`, `rustup`, etc. Per-project versions when
needed; global defaults via `mise/config.toml`. The after-script installs
that config on first apply and whenever it changes.

Mise owns Neovim and tree-sitter on both platforms. Homebrew owns chezmoi
on macOS; its standalone installer owns it on Linux. Linux also uses mise
for Starship, Atuin, gitleaks, and Coder; macOS uses Homebrew for those tools.
Fish activates mise before prompt/history initialization and uses shims in
non-interactive sessions. macOS build flags resolve `brew --prefix`, so
Intel, Apple Silicon, and custom Homebrew prefixes work.

The [Coder CLI](https://coder.com/docs/install/cli/) is installed by the
bootstrap and updated by `devupdate`. To connect it to your deployment,
run `coder login https://your-coder-host` after installation.

### History—Atuin

Searchable shell history with vim-mode keybindings, compact UI, and
sync v2 enabled (encrypted, end-to-end). Built-in secrets filter
catches AWS keys, GitHub PATs, Slack tokens, and Stripe keys before
they hit the database.

## What's deliberately not here

- **No LSP / autocomplete plugins in Neovim.** Treesitter and Copilot
  cover the editing this config is meant for. Adding `mason` +
  `lspconfig` + a completion engine would roughly double the plugin
  count for marginal value at this scale; Zed is the heavier editor
  for when deeper static analysis is genuinely needed.
- **No AI in nvim beyond Copilot inline.** No Avante, no
  CodeCompanion, no ChatGPT plugins. Conversational AI lives in a
  dedicated tool, not the editor.
- **No tmux auto-launch from fish.** I want explicit control over when
  a tmux session starts.
- **No shell framework (oh-my-zsh, prezto, etc.).** Not running zsh,
  and frameworks add startup latency and indirection that the small
  number of plugins here doesn't justify.

## Updating and migrating existing installations

Run `devupdate` from fish to update system packages, global mise tools,
Fisher, and the optional CLI/editor tools that are installed. It continues
independent updates after failures, prints the failed steps, and returns
nonzero if anything failed. Package cleanup only runs after a successful
upgrade. Project-specific mise versions are left alone.

After pulling these changes:

```bash
chezmoi diff
chezmoi apply
```

Start a new fish session, then check `type -a nvim chezmoi starship atuin`
and `nvim --version`. Neovim should resolve to mise's 0.11.x installation;
this intentionally moves machines running 0.12+ back to the supported
Treesitter combination. Run `:TSUpdate` inside Neovim after switching.

Old Homebrew Neovim installations, mise chezmoi installations, and Linux
standalone Starship/Atuin/gitleaks binaries are not automatically removed.
Once the intended binaries resolve first, remove obsolete copies through
their original installer if desired. Removing a tool from `Brewfile` or
mise's config alone does not uninstall it. Existing Neovim lockfiles remain
locally owned; the `create_` bootstrap pins are still preserved.

## Validation

The single GitHub Actions job renders macOS and Linux templates, runs
ShellCheck and fish/Lua syntax checks, parses TOML and Git config, exercises
`devupdate` with fake updaters, and scans Git history with gitleaks. It does
not install the full dotfiles stack or run the bootstrap scripts.

To run the same checks locally, install Python 3.11+, chezmoi, fish,
ShellCheck, Lua (`luac`), and gitleaks, then run:

```bash
python3 scripts/check.py
gitleaks git --redact --no-banner
```

## Performance

Historical baseline (before the compatibility pin and eager Treesitter loading),
measured on a MacBook Pro (M2 Pro, 16 GB, macOS 26.4.1) using
`hyperfine --warmup 3 --runs 50 <cmd>`:

|                                                 | Mean ± σ         | Range          |
| ----------------------------------------------- | ---------------- | -------------- |
| `fish -i -c exit`                               | 65.9 ms ± 1.6 ms | 63.2 – 71.2 ms |
| `nvim --headless +q` (no buffer)                | 26.6 ms ± 1.3 ms | 24.2 – 30.2 ms |
| `nvim --headless <file> +q` (Treesitter active) | 46.7 ms ± 1.1 ms | 44.1 – 49.8 ms |

Larger files (a few thousand lines, more Treesitter and gitsigns work)
push the upper bound higher; the numbers above are for opening
`lua/plugins/treesitter.lua` (~50 lines) inside this repo.

## Layout

```
.
├── .chezmoi.toml.tmpl                  # prompts for machine-local Git email
├── .chezmoiignore                      # what chezmoi shouldn't apply
├── .chezmoiscripts/                    # run_onchange_ bootstrap scripts
│   ├── run_onchange_before_install-brewfile.sh.tmpl        # macOS: brew bundle
│   ├── run_onchange_before_install-packages-linux.sh.tmpl  # Linux: apt dependencies
│   ├── run_onchange_after_00-install-mise-tools.sh.tmpl     # install rendered mise config
│   ├── run_onchange_after_install-fish-plugins.sh.tmpl
│   └── run_onchange_after_install-tmux-plugins.sh.tmpl
├── .github/workflows/check.yml         # lightweight validation
├── scripts/check.py                    # local/CI checks
├── tests/test_devupdate.py              # mocked updater regression tests
├── .gitignore                          # repo-level secret-shaped patterns
├── .pre-commit-config.yaml             # gitleaks hook
├── Brewfile                            # Homebrew dependencies
├── dot_gitconfig.tmpl                  # → ~/.gitconfig  (per-machine email and OS settings)
├── dot_tmux.conf                       # → ~/.tmux.conf
└── private_dot_config/                 # → ~/.config/  (chmod 700)
    ├── ghostty/config
    ├── mise/config.toml.tmpl
    ├── nvim/
    │   ├── init.lua
    │   ├── create_lazy-lock.json       # bootstrap plugin pins (create_)
    │   └── lua/
    │       ├── config/                 # options, keymaps, lazy bootstrap
    │       └── plugins/                # one file per plugin
    ├── private_atuin/                  # → ~/.config/atuin/  (chmod 700)
    │   └── private_config.toml
    ├── private_fish/                   # → ~/.config/fish/   (chmod 700)
    │   ├── config.fish
    │   ├── fish_plugins
    │   └── functions/devupdate.fish
    ├── starship.toml
    └── zed/
        └── private_settings.json       # → ~/.config/zed/settings.json (0600)
```

The `dot_` and `private_` prefixes are [chezmoi
attributes](https://www.chezmoi.io/reference/source-state-attributes/)—`dot_`
becomes a leading `.`, `private_` enforces `chmod 0700`/`0600`.
