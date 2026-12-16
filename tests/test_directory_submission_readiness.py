import hashlib
import json
import re
import struct
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


RELEASE_EXCLUDE = ROOT / ".github" / "release-exclude.txt"


def release_exclude_paths():
    lines = RELEASE_EXCLUDE.read_text(encoding="utf-8").splitlines()
    return [
        line.strip().rstrip("/")
        for line in lines
        if line.strip() and not line.strip().startswith("#")
    ]


def release_files():
    """Tracked files that the release workflow copies to the release branch."""
    output = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        check=True,
        capture_output=True,
    ).stdout.decode("utf-8")
    excluded = release_exclude_paths()
    return sorted(
        name
        for name in output.split("\0")
        if name
        and not any(name == p or name.startswith(p + "/") for p in excluded)
    )


class DirectorySubmissionReadinessTests(unittest.TestCase):
    def test_readme_names_all_supported_clients_and_canonical_guides(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")

        for expected in (
            "Claude (web, desktop, and Cowork)",
            "ChatGPT (web and desktop)",
            "https://claude.ai/directory/factiq",
            "https://www.factiq.com/claude",
            "https://www.factiq.com/chatgpt",
            "https://www.factiq.com/claude-code",
            "https://www.factiq.com/codex",
        ):
            self.assertIn(expected, readme)

    def test_manifests_have_complete_factiq_publisher_metadata(self):
        plugin = json.loads(
            (ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        codex = json.loads(
            (ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        marketplace = json.loads(
            (ROOT / ".claude-plugin" / "marketplace.json").read_text(
                encoding="utf-8"
            )
        )

        expected_publisher = {
            "name": "FactIQ",
            "url": "https://www.factiq.com",
        }
        self.assertEqual(plugin["author"], expected_publisher)
        self.assertEqual(codex["author"], expected_publisher)
        self.assertEqual(codex["interface"]["developerName"], "FactIQ")
        self.assertEqual(
            codex["interface"]["websiteURL"], "https://www.factiq.com"
        )
        self.assertEqual(
            codex["interface"]["privacyPolicyURL"],
            "https://www.factiq.com/privacy",
        )
        self.assertEqual(
            codex["interface"]["termsOfServiceURL"],
            "https://www.factiq.com/legal",
        )
        self.assertEqual(
            plugin["repository"], "https://github.com/defog-ai/factiq-plugin"
        )
        self.assertEqual(plugin["license"], "MIT")
        self.assertEqual(plugin["privacyPolicyUrl"], "https://www.factiq.com/privacy")
        self.assertEqual(plugin["icon"], "./.claude-plugin/icon.png")
        self.assertTrue((ROOT / plugin["icon"]).is_file())
        self.assertTrue(plugin["keywords"])
        self.assertTrue(marketplace["description"])
        self.assertEqual(marketplace["owner"], expected_publisher)

    def test_marketplace_entry_repeats_the_plugin_description(self):
        plugin = json.loads(
            (ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        marketplace = json.loads(
            (ROOT / ".claude-plugin" / "marketplace.json").read_text(
                encoding="utf-8"
            )
        )
        (entry,) = marketplace["plugins"]
        self.assertEqual(entry["description"], plugin["description"])

    def test_release_files_meet_the_directory_file_policy(self):
        # The Claude plugin directory reads the `release` branch, which holds
        # main without the paths in .github/release-exclude.txt. From an
        # organization that is not Verified, the directory refuses any file
        # that is not Markdown, text, JSON, YAML or a PNG, JPEG, GIF, WebP or
        # ICO image, any file that starts with #!, and package manager
        # configuration. It holds a version for review when a file is over
        # 256 KiB or the plugin has more than 512 files.
        allowed_suffixes = {
            ".md", ".txt", ".json", ".yaml", ".yml",
            ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico",
        }
        allowed_names = {"LICENSE", ".gitignore"}
        image_suffixes = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico"}
        package_manager_files = {
            "package.json", "package-lock.json", "pnpm-workspace.yaml",
            "pnpm-lock.yaml", "yarn.lock", ".npmrc", ".yarnrc.yml",
            "pyproject.toml", "requirements.txt", "uv.lock", "Pipfile",
        }

        files = release_files()
        self.assertTrue(files)
        self.assertLessEqual(len(files), 512)
        for name in files:
            path = ROOT / name
            self.assertFalse(path.is_symlink(), name)
            self.assertNotEqual(path.name, ".DS_Store", name)
            self.assertNotIn(path.name, package_manager_files, name)
            suffix = path.suffix.lower()
            self.assertTrue(
                suffix in allowed_suffixes or path.name in allowed_names,
                f"{name} is not a file type the directory accepts",
            )
            data = path.read_bytes()
            self.assertFalse(data.startswith(b"#!"), f"{name} starts with #!")
            if suffix in image_suffixes:
                continue
            self.assertLessEqual(len(data), 256 * 1024, name)
            self.assertNotIn(b"\x00", data, f"{name} holds a NUL byte")
            try:
                data.decode("utf-8")
            except UnicodeDecodeError:
                self.fail(f"{name} is not UTF-8 text")

    def test_release_exclude_list_keeps_tests_and_ci_off_the_release_branch(self):
        excluded = release_exclude_paths()
        self.assertIn("tests", excluded)
        self.assertIn(".github", excluded)
        for name in release_files():
            self.assertFalse(name.endswith(".py"), name)

    def test_release_holds_one_image_the_icon_at_the_directory_path(self):
        # The directory refuses a version with an image or font that its
        # review cannot check ("Images or fonts that can't be checked"). It
        # refused v0.50.26, which held only assets/factiq-logo.png. Its
        # validation asks for the icon at .claude-plugin/icon.png. So the
        # release branch holds that one image and no other. The icon is the
        # same image as the logo that Codex reads from assets/ on main.
        icon = ".claude-plugin/icon.png"
        binary_suffixes = {
            ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".svg",
            ".woff", ".woff2", ".ttf", ".otf", ".eot",
        }
        release_images = [
            name
            for name in release_files()
            if Path(name).suffix.lower() in binary_suffixes
        ]
        self.assertEqual(release_images, [icon])
        self.assertEqual(
            (ROOT / icon).read_bytes(),
            (ROOT / "assets" / "factiq-logo.png").read_bytes(),
        )
        # These are the bytes of the logo in the live version, v0.41.1
        # (c055457). A changed image needs a new review in the directory, so
        # change this value only when you mean to change the image.
        self.assertEqual(
            hashlib.sha256((ROOT / icon).read_bytes()).hexdigest(),
            "3b7bc0447b0612514780bc363f5a205710ef66de15daed4524ac4624998161e3",
        )

    def test_readme_shows_the_animation_by_a_full_url_with_a_commit(self):
        # The animation is not on the release branch, so a relative link
        # would break in the copy of the README that the directory reads.
        # The URL names a commit, so a published version keeps its animation
        # when the file on main changes.
        animation = "assets/factiq-claude-code-demo.gif"
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn(animation, release_exclude_paths())
        self.assertTrue((ROOT / animation).is_file())
        pinned = re.compile(
            r"https://raw\.githubusercontent\.com/defog-ai/factiq-plugin/"
            r"[0-9a-f]{40}/" + re.escape(animation)
        )
        self.assertEqual(len(pinned.findall(readme)), 1)
        # No other link to a file that the release branch does not hold.
        rest = pinned.sub("", readme)
        for excluded in release_exclude_paths():
            self.assertNotRegex(
                rest,
                r"""[(\s"'=]\.?/?""" + re.escape(excluded) + r"(/|\b)",
                excluded,
            )

    def test_claude_and_codex_versions_stay_in_sync(self):
        claude = json.loads(
            (ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        codex = json.loads(
            (ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        self.assertEqual(claude["version"], codex["version"])

    def test_codex_listing_copy_and_assets_fit_directory_constraints(self):
        manifest = json.loads(
            (ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8")
        )
        interface = manifest["interface"]

        expected_long_description = (
            "FactIQ gives ChatGPT and Codex primarily read-only access to sourced "
            "investment and economic data through one normalized warehouse. "
            "Research official statistics across the US, UK, EU, China, India, "
            "Singapore, and international institutions; inspect company filings "
            "and earnings-call intelligence; query market movements, business news, "
            "executive media appearances, trade, and satellite-derived signals "
            "such as rainfall, fires, air quality, nighttime lights, shipping, and "
            "reservoir levels. FactIQ can discover datasets, run read-only SQL, "
            "calculate comparisons, return sourced analysis, and create inline "
            "charts. A FactIQ account is required to connect. FactIQ records "
            "connector tool inputs and outputs for reliability and support as "
            "described in the privacy policy. `send_feedback` is the only write "
            "tool and sends a short issue report to the FactIQ team; it does not "
            "modify research data."
        )
        expected_prompts = [
            "Compare US inflation and unemployment since 2020 and explain the "
            "turning points.",
            "What did Microsoft say about AI spending in its latest earnings call, "
            "and how does that compare with filed results?",
            "Compare Punjab rainfall and fire activity during the 2024 and 2025 "
            "monsoon seasons.",
        ]

        self.assertEqual(
            interface["shortDescription"], "Investment and economic data"
        )
        self.assertEqual(interface["longDescription"], expected_long_description)
        self.assertEqual(interface["defaultPrompt"], expected_prompts)
        self.assertLessEqual(len(interface["shortDescription"]), 30)
        self.assertLessEqual(len(interface["defaultPrompt"]), 3)
        for prompt in interface["defaultPrompt"]:
            self.assertLessEqual(len(prompt), 128)

        for field in ("composerIcon", "logo"):
            relative_path = interface[field]
            self.assertTrue(relative_path.startswith("./assets/"))
            asset = ROOT / relative_path.removeprefix("./")
            self.assertTrue(asset.is_file())
            self.assertLessEqual(asset.stat().st_size, 5 * 1024 * 1024)
            png = asset.read_bytes()
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            width, height = struct.unpack(">II", png[16:24])
            self.assertEqual(width, height)
            self.assertGreaterEqual(width, 48)
            self.assertLessEqual(width, 4096)

    def test_skill_uses_current_market_contract_without_broad_permissions(self):
        skill = (ROOT / "skills" / "factiq" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("allowed-tools:", skill)
        self.assertIn(
            "`get_market_data` (`asset`, `data_type?`, `frequency?`, `limit?`, `offset?`)",
            skill,
        )
        for legacy_parameter in ("`function`", "`outputsize?`"):
            self.assertNotIn(legacy_parameter, skill)

    def test_setup_covers_terminal_and_terminal_free_auth(self):
        setup = (ROOT / "SETUP.md").read_text(encoding="utf-8")
        for expected in (
            "Claude Code",
            "/mcp",
            "Cowork has no terminal",
            "Customize → Plugins",
            "get_data_catalog",
            "Do not ask",
        ):
            self.assertIn(expected, setup)

    def test_skill_tells_claude_app_users_how_to_connect(self):
        # Adding the plugin in a Claude app does not connect its MCP server, and
        # those apps have no /mcp, so the skill must name the in-app path. The
        # description is the only skill text that is always in context.
        skill = (ROOT / "skills" / "factiq" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        frontmatter = skill.split("---", 2)[1]
        self.assertIn("ask the user to connect FactIQ", frontmatter)
        self.assertIn("Customize → Plugins → FactIQ → Connect", frontmatter)
        # The skill must not stop the host from using its other tools.
        self.assertNotIn("instead of answering", " ".join(frontmatter.split()))
        self.assertIn("A web answer is allowed", " ".join(frontmatter.split()))
        self.assertIn("**Claude web, desktop, and Cowork**", skill)
        self.assertEqual(skill.count("Customize → Plugins → FactIQ"), 3)

    def test_skill_description_fits_the_length_limit(self):
        # Claude rejects a skill description longer than 1024 characters.
        skill = (ROOT / "skills" / "factiq" / "SKILL.md").read_text(
            encoding="utf-8"
        )
        frontmatter = skill.split("---", 2)[1]
        folded = frontmatter.split("description: >", 1)[1]
        self.assertLessEqual(len(" ".join(folded.split())), 1024)


if __name__ == "__main__":
    unittest.main()


def test_main_skill_fits_one_read_and_links_to_local_references():
    path = ROOT / "skills/factiq/SKILL.md"
    assert path.stat().st_size <= 12_000
    skill = path.read_text(encoding="utf-8")
    assert "Skip `get_data_catalog` for a named company" in " ".join(skill.split())
    for reference in (
        "workflow.md", "output/research.md", "data/filings.md",
        "data/calls.md", "data/media.md", "data/tools.md",
    ):
        assert f"references/{reference}" in skill
        assert (ROOT / "references" / reference).is_file()
