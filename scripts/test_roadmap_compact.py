"""Keep all About > The Next Chapters cards concise and traceable."""
import json
import sys
import unittest
from copy import deepcopy
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from project_roadmap import DATA, MAX_DELIVERED, MAX_NEXT, render, validate


import governance_page


class GovernanceReviewTests(unittest.TestCase):
    def test_review_levels_and_escaped_specialist_scope(self):
        data = deepcopy(governance_page.DATA)
        data['changes'] = data['changes'][:3]
        data['changes'][1]['review']['level'] = 'editorial-review'
        specialist = {'level': 'independent-specialist-review',
                      'independent_reviewer': 'Test reviewer <fixture>',
                      'reviewed_on': '2026-01-01',
                      'review_note': 'Test scope & limitations'}
        data['changes'][2]['review'] = specialist
        data['corrections'] = [{
            'id': 'COR-0001', 'revision_id': data['changes'][2]['id'],
            'status': 'clarified', 'article_slug': 'old-assyrian-trade',
            'original_problem': 'Fixture problem', 'editorial_action': 'Fixture action',
            'evidence_note': 'Fixture evidence', 'date': '2026-01-01',
            'review': specialist,
        }]
        with patch.object(governance_page, 'DATA', data):
            html = governance_page.render(lambda *args: '')
        self.assertIn(' / automated checks only</small>', html)
        self.assertIn(' / editorial review</small>', html)
        self.assertIn(' / independent specialist review</small>', html)
        self.assertEqual(html.count('Independent specialist review: not recorded.'), 2)
        self.assertEqual(html.count('Test reviewer &lt;fixture&gt; (2026-01-01). Scope: Test scope &amp; limitations'), 2)
        self.assertNotIn('Test reviewer <fixture>', html)

    def test_incomplete_or_misclassified_review_rejected(self):
        for review in (
            {'level': 'independent-specialist-review'},
            {'level': 'editorial-review', 'independent_reviewer': 'Fixture'},
            {'level': 'unknown'},
        ):
            with self.assertRaises(ValueError):
                governance_page.render_review(review)


class CompactRoadmapTests(unittest.TestCase):
    def test_all_milestones_retained_and_summaries_short(self):
        items = validate()
        self.assertEqual(len(items), 25)
        self.assertEqual(items[0]['id'], 'foundation')
        self.assertEqual(items[-1]['id'], 'assyrian-persecution')
        self.assertTrue(all(len(m['delivered']) <= MAX_DELIVERED and
                            len(m['next']) <= MAX_NEXT for m in items))
        self.assertLess(sum(len(m['delivered']) + len(m['next']) for m in items), 6500)
        self.assertEqual({m['status'] for m in items}, {'available', 'in-progress', 'on-hold'})
        self.assertEqual(next(m['status'] for m in items if m['id'] == 'submission'), 'on-hold')

    def test_renderer_retains_each_title_status_and_two_fields(self):
        markup = render()
        self.assertEqual(markup.count('<strong>Delivered:</strong>'), 25)
        self.assertEqual(markup.count('<strong>Next:</strong>'), 25)
        self.assertEqual(markup.count('class="roadmap-status"'), 25)
        for item in DATA['milestones']:
            self.assertIn('id="milestone-' + item['id'] + '"', markup)

    def test_persecution_milestone_tracks_live_catalogue(self):
        counts = json.loads((ROOT / 'static/persecution-records.json').read_text(encoding='utf-8'))
        item = next(m for m in DATA['milestones'] if m['id'] == 'assyrian-persecution')
        self.assertIn(str(len(counts['records'])), item['delivered'])
        self.assertIn('heat map', item['delivered'])
        self.assertIn('Audit', item['next'])


if __name__ == '__main__':
    unittest.main()
