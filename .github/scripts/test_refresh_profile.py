import unittest
import xml.etree.ElementTree as ET

from language_icons import LANGUAGE_ICONS
from profile_cards import header
from refresh_profile import landmark_repos


def repo(name, pushed, *, updated=None, fork=False, archived=False):
    return {
        "name": name,
        "pushed_at": pushed,
        "updated_at": updated or pushed,
        "fork": fork,
        "archived": archived,
    }


class LandmarkReposTest(unittest.TestCase):
    def test_top_four_use_push_time_not_metadata_update_time(self):
        repos = [
            repo("StaleButEdited", "2026-01-01T00:00:00Z", updated="2026-11-26T00:00:00Z"),
            repo("First", "2026-11-20T00:00:00Z"),
            repo("Fifth", "2026-11-21T00:00:00Z"),
            repo("Second", "2026-11-22T00:00:00Z"),
            repo("Third", "2026-11-24T00:00:00Z"),
            repo("Fourth", "2026-11-25T00:00:00Z"),
        ]

        self.assertEqual(
            [repo["name"] for repo in landmark_repos(repos)],
            ["Fourth", "Third", "Second", "Fifth"],
        )

    def test_excludes_profile_fork_archived_and_empty_repos(self):
        repos = [
            repo("vm451", "2026-11-26T00:00:00Z"),
            repo("Active", "2026-11-20T00:00:00Z"),
            repo("Forked", "2026-11-25T00:00:00Z", fork=True),
            repo("Archived", "2026-11-25T00:00:00Z", archived=True),
            repo("Empty", None),
        ]

        self.assertEqual([repo["name"] for repo in landmark_repos(repos)], ["Active"])

    def test_fractional_push_timestamps_order_correctly(self):
        repos = [
            repo("WholeSecond", "2026-11-25T18:30:35Z"),
            repo("FractionalSecond", "2026-11-25T18:30:35.123Z"),
        ]

        self.assertEqual(
            [repo["name"] for repo in landmark_repos(repos)],
            ["FractionalSecond", "WholeSecond"],
        )


class LanguageIconsTest(unittest.TestCase):
    def test_official_marks_are_full_color_valid_svg(self):
        self.assertEqual(list(LANGUAGE_ICONS), ["Swift", "Rust", "Python", "TypeScript"])
        required_colors = {
            "Swift": ("#f05138", "#fff"),
            "Rust": ("#ffffff",),
            "Python": ("#5a9fd4", "#306998", "#ffd43b", "#ffe873"),
            "TypeScript": ("#3178c6", "#fff"),
        }
        for language, icon in LANGUAGE_ICONS.items():
            with self.subTest(language=language):
                ET.fromstring(
                    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{icon["view_box"]}">{icon["mark"]}</svg>'
                )
                mark = icon["mark"].lower()
                for color in required_colors[language]:
                    self.assertIn(color, mark)

    def test_header_embeds_original_marks_instead_of_monochrome_glyphs(self):
        svg = header({
            "login": "VM451",
            "bio": "ship features, not lines",
            "avatar": "data:image/png;base64,",
        })

        ET.fromstring(svg)
        self.assertNotIn('viewBox="0 0 24 24"', svg)
        self.assertIn('viewBox="-252 343.9 106.1 106.1"', svg)
        self.assertIn('viewBox="0 0 28.752014 28.767818"', svg)
        self.assertIn('viewBox="0 0 111.161354 112.389003"', svg)
        self.assertIn('viewBox="0 0 128 128"', svg)


if __name__ == "__main__":
    unittest.main()
