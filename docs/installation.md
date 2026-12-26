# Install Chtets

Choose the method that fits your assistant.

- **For one conversation**, attach the [compact prompt](portable-prompt.md) and ask the assistant to use it on your text.
- **For repeated use**, install the skill with the CLI or copy the folder by hand. Both methods give your assistant access to the reference files.

Chtets needs no server, API key or subscription of its own. Your assistant’s access requirements still apply. Python is only needed for maintenance work such as validation and packaging.

These instructions reflect the documentation checked on September 19, 2026. Some installation paths still need end-to-end testing.

## Option 1: use the Skills CLI

The third-party [Vercel Skills CLI](https://github.com/vercel-labs/skills#install-a-skill) requires npm, npx and Git. The [package metadata](https://github.com/vercel-labs/skills/blob/main/package.json) listed Node.js 22.20.0 or later at the time of the check. You can skip the installer and Node.js by using option 2.

To see what the CLI would find, run this from your project folder.

```sh
npx skills add RIV1992/chtets --list
```

Run this command to install Chtets.

```sh
npx skills add RIV1992/chtets --skill chtets
```

Choose your assistant and check the destination. The default is the current project. Add `--global` to make the skill available across projects. Add `--copy` if you want independent files instead of symbolic links.

## Option 2: copy the skill folder

[Download Chtets 1.2.2](https://github.com/RIV1992/chtets/releases/download/v1.2.2/chtets-v1.2.2.zip) and unzip it. Copy the `chtets/` folder to one of the locations below. Keep `SKILL.md` and `references/` together.

If you prefer the full repository, choose **Code → Download ZIP** on GitHub and extract the archive, or clone it.

```sh
git clone https://github.com/RIV1992/chtets.git
cd chtets
```

In the full repository, the folder to copy is `skills/chtets/`.

| Agent | One project | All your projects | How to invoke |
| --- | --- | --- | --- |
| Codex CLI / IDE extension | `.agents/skills/chtets/` | `~/.agents/skills/chtets/` | `$chtets`, or select through `/skills`. [Official guide](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) |
| Claude Code | `.claude/skills/chtets/` | `~/.claude/skills/chtets/` | `/chtets` followed by your request. [Official guide](https://code.claude.com/docs/en/skills#choose-where-skills-load) |
| Gemini CLI | `.gemini/skills/chtets/` | `~/.gemini/skills/chtets/` | Ask it to use Chtets. Check discovery with `/skills list`. [Official guide](https://geminicli.com/docs/cli/skills/) |
| OpenCode | `.opencode/skills/chtets/` | `~/.config/opencode/skills/chtets/` | Ask it to load Chtets through its skill tool. [Official guide](https://opencode.ai/docs/skills/) |
| GitHub Copilot in VS Code | `.github/skills/chtets/` | `~/.copilot/skills/chtets/` | `/chtets` in chat. `/skills` opens configuration. [Official guide](https://code.visualstudio.com/docs/agent-customization/agent-skills) |

Project paths start at the root of the project you want to work on. For a personal installation, `~` means your home directory. In PowerShell, use `$HOME`.

Install the skill where your assistant runs. For WSL use the Linux filesystem and paths. For a remote agent or container, install inside that environment.

[Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) looks for project skills between the working directory and the repository root. [Claude Code](https://code.claude.com/docs/en/skills#use-skills-in-cowork-and-cloud-sessions) also supports nested scopes. A personal installation on your machine may be unavailable in the cloud.

### macOS / Linux example

Run this from the downloaded repository root. It installs Chtets for your local Codex user and stops if a copy already exists.

```sh
chtets_parent="$HOME/.agents/skills"
if [ -e "$chtets_parent/chtets" ] || [ -L "$chtets_parent/chtets" ]; then
  echo "Chtets already exists. Back it up and review the update first."
else
  mkdir -p "$chtets_parent"
  cp -R skills/chtets "$chtets_parent/chtets"
fi
```

For another agent, change only `chtets_parent` to the corresponding parent directory in the table.

### Windows PowerShell example

For local Codex, run this from the downloaded repository root.

```powershell
$chtetsParent = Join-Path $HOME ".agents/skills"
$chtetsTarget = Join-Path $chtetsParent "chtets"
if (Test-Path -LiteralPath $chtetsTarget) {
    throw "Chtets already exists. Back it up and review the update first."
}
New-Item -ItemType Directory -Path $chtetsParent -Force | Out-Null
Copy-Item -LiteralPath ".\skills\chtets" -Destination $chtetsTarget -Recurse
```

For another assistant, change `$chtetsParent` to the corresponding parent folder in the table.

## Transfer to another device

To use the same version on both devices, download the same ZIP from [Releases](https://github.com/RIV1992/chtets/releases).

- From a skill ZIP, extract the `chtets/` folder and copy it to a destination in the table.
- From GitHub’s **Download ZIP**, look inside the repository for `skills/chtets/`. Upload only the skill folder if your client accepts it.
- If the installer created a symbolic link, copy the folder it points to or reinstall on the new device. See [copy installation](https://github.com/vercel-labs/skills#installation-methods).

To build your own archive, see [maintainer tools](development.md#maintainer-tools).

## Check that it works

Start a fresh session. Select Chtets using the instructions in the table and try this request.

```text
Use the installed chtets skill. First confirm the SKILL.md path you loaded.
Then shorten this message to at most 45 words, keeping every condition:

We expect the review to finish on Thursday. If the final test passes,
we plan to deploy on Friday. Please confirm by Wednesday whether
your team can join the review. The deployment date is not confirmed.
```

If the assistant shows which skill it selected or which file it opened, check that record. A good edit alone can’t confirm that Chtets loaded.

Read the reply as a member of the team. Do you know you need to reply by Wednesday? Is Thursday still an estimate? Does Friday still depend on the test?

## Other agents and chat interfaces

For other assistants, check the documented import method, folder and permissions. If your assistant can read local files, it can open the references it needs from the full folder.

In a regular chat, use the [compact prompt](portable-prompt.md) or the [extended prompt](portable-prompt-extended.md). The extended version includes all six guides, so pasting it takes up more space even when you need only one. Neither includes research or evaluation records. Give the assistant the text itself if it can’t open a link, and attach it again in a new chat if necessary.

Installing Chtets in local Codex doesn’t make it available everywhere in ChatGPT. See [plugin packaging](https://learn.chatgpt.com/docs/build-skills#distribute-skills-with-plugins) for wider distribution.

## Troubleshooting and updates

| Symptom | What to check |
|---|---|
| Chtets is missing | The path should end in `chtets/SKILL.md` with that exact capitalization. Look for an extra `chtets/` level and check the active project and environment. |
| An older version loads | Look for a second copy in your project or home folder. Different assistants choose between copies differently. Back up your changes first. |
| A reference won’t open | Check that the entire folder is on the same device as the assistant, with relative paths intact. |
| Gemini can’t find Chtets | Run `/skills reload`, then `/skills list`. You may have to approve activation. [Gemini guide](https://geminicli.com/docs/cli/skills/) |
| OpenCode hides Chtets | Check whether the skill tool is enabled and whether it can open `chtets`. [OpenCode permissions](https://opencode.ai/docs/skills/#configure-permissions) |
| The assistant sounds certain about a source it hasn’t read | Supply the source or enable the appropriate tools. Ask which passages it checked. Chtets doesn’t add browsing access. |

Before an update, save your changes and keep private writing profiles in a separate location. Compare the versions, replace only the installed `chtets/` folder and repeat the loading check.
