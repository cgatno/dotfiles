function devupdate --description "Update development tools and report failed steps"
    set -l failures

    # Refresh metadata before upgrading; only clean up successful upgrades.
    if type -q brew
        echo "🍺 Updating Homebrew..."
        if brew update
            if brew upgrade -y
                brew cleanup; or set -a failures "brew cleanup"
            else
                set -a failures "brew upgrade"
            end
        else
            set -a failures "brew update"
        end
    else if type -q apt-get
        echo "📦 Updating apt packages..."
        if sudo apt-get update
            if sudo apt-get upgrade -y
                sudo apt-get autoremove -y; or set -a failures "apt autoremove"
            else
                set -a failures "apt upgrade"
            end
        else
            set -a failures "apt update"
        end
    else
        set -a failures "system package manager unavailable"
    end

    echo "🔧 Updating mise..."
    if type -q mise
        # Homebrew updates its own mise; only self-update the standalone binary.
        if test (command -v mise) = "$HOME/.local/bin/mise"
            mise self-update -y; or set -a failures "mise self-update"
        end
        # Keep project-specific versions untouched, regardless of current directory.
        mise upgrade --global; or set -a failures "mise upgrade"
    else
        set -a failures "mise unavailable"
    end

    # Linux's chezmoi comes from the standalone installer, not mise/apt.
    if test (uname -s) = Linux; and type -q chezmoi
        chezmoi upgrade; or set -a failures "chezmoi upgrade"
    end

    echo "🐟 Updating Fisher plugins..."
    fisher update; or set -a failures "fisher update"

    if type -q claude
        echo "🤖 Updating Claude CLI..."
        claude update; or set -a failures "claude update"
    end

    if type -q codex
        echo "🤖 Updating Codex CLI..."
        codex update; or set -a failures "codex update"
    end

    if type -q gcloud
        echo "☁️ Updating Google Cloud CLI..."
        gcloud --quiet components update; or set -a failures "gcloud components update"
    end

    if type -q nvim
        echo "📝 Updating lazy.nvim..."
        nvim --headless "+Lazy! sync" +qa; or set -a failures "lazy.nvim sync"
    end

    if test (count $failures) -gt 0
        printf 'Update failed: %s\n' $failures >&2
        return 1
    end
    echo "✅ All available updates completed."
    return 0
end
