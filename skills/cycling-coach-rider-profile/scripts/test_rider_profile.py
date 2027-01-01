"""Expected values worked out by hand from the made-up rider in example.json. Run by build.sh."""
import copy
import json
import tempfile
import unittest
from unittest import mock
from pathlib import Path

import rider_profile as rp

EXAMPLE = json.loads((Path(__file__).parent / 'example.json').read_text(encoding='utf-8'))


def power(**changes):
    return {k: v for k, v in {**EXAMPLE['power'], **changes}.items() if v is not None}


class RiderType(unittest.TestCase):
    def test_scores_by_hand(self):
        # 1000/260, 480/260, 300/260 and 240/260 give 0.4755, 0.4945, 0.2692 and 0.5385; 75 kg gives 0.6
        want = {'rouleur': .7454, 'time_trialist': .6069, 'sprinter': .4812, 'puncheur': .4586, 'climber': .6392, 'all_rounder': .7132}
        for name, score in rp.rider_type(power()).items():
            self.assertAlmostEqual(score, want[name], 3, name)

    def test_unknown_counts_as_average(self):
        self.assertAlmostEqual(rp.rider_type(power(late_loss_pct=None))['rouleur'], .7454 - .15, 3)
        self.assertEqual(rp.verdict(power(**{'late_loss_pct': None, '60min': None}))['missing'], ['long', 'durable'])

    def test_durable(self):
        for given, want in (({'late_loss_pct': 4.9}, 1), ({'late_loss_pct': 5}, .5), ({'late_loss_pct': 10}, .5), ({'late_loss_pct': 11}, 0),
                            ({'late_loss_pct': 4, 'late_loss_rides': 2}, None), ({'late_loss_rides': 2, 'multi_day_loss_pct': -5}, 1),
                            ({'late_loss_pct': 15, 'multi_day_loss_pct': 0}, 0)):
            self.assertEqual(rp.durable(power(**given)), want, given)

    def test_close_types_are_named_together(self):
        self.assertEqual(rp.verdict(power())['fits_best'], ['rouleur'])
        self.assertEqual(rp.verdict(power(late_loss_pct=7))['fits_best'], ['climber', 'time_trialist', 'rouleur'])

    def test_lighter_is_more_climber(self):
        scores = [rp.rider_type(power(kg=kg))['climber'] for kg in (60, 75, 95)]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(rp.rider_type(power(kg=62, sex='f')), rp.rider_type(power()))

    def test_bad_values_are_refused(self):
        for bad in ({'kg': None}, {'5min': None}, {'5min': 250}, {'kg': -1}, {'kg': '75'}, {'sex': 'x'}, {'20min': float('nan')}):
            with self.assertRaises(rp.DataError, msg=bad):
                rp.rider_type(power(**bad))


class Document(unittest.TestCase):
    def test_no_score_in_the_type_chart(self):
        b = next(b for p in EXAMPLE['pages'] for b in p['blocks'] if b['kind'] == 'type_web')
        words = rp.re.findall(r'>([^<]+)</text>', rp.type_web(rp.Doc(EXAMPLE), b, ''))
        self.assertEqual(len(words), 12)
        self.assertFalse(any(c.isdigit() for w in words for c in w))

    def test_numbers_per_language(self):
        self.assertEqual(rp.Doc({'lang': 'nl'}).num(1173), '1.173')
        self.assertEqual(rp.Doc({'lang': 'nl'}).num(3.25), '3,3')
        self.assertEqual(rp.Doc({'lang': 'en'}).num(5.0), '5')
        with self.assertRaises(rp.DataError):
            rp.Doc({'lang': 'xx'})

    def test_nothing_above_a_title(self):
        page = rp.html(EXAMPLE)
        self.assertRegex(page, r'<section class="page"><h1>')
        self.assertNotRegex(page, r'</(p|div)><h1|<div class="(b|goal|goal main)">(?!<h2>|<svg|<div class="(tiles|goal|goal main|callout|work)"|<table)')

    def test_browser_in_a_playwright_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            for place in ('chromium', 'chromium-1234/chrome-linux/chrome'):
                root = Path(folder) / place.replace('/', '_')
                program = root / place
                program.parent.mkdir(parents=True)
                program.touch()
                with mock.patch.dict(rp.os.environ, {'PLAYWRIGHT_BROWSERS_PATH': str(root), 'RIDER_PROFILE_BROWSER': ''}), \
                        mock.patch.object(rp.shutil, 'which', return_value=None), \
                        mock.patch.object(rp.os.path, 'isfile', side_effect=lambda p: str(p).startswith(str(root)) and rp.os.path.exists(p)):
                    self.assertEqual(rp.browser(), str(program))

    def test_text_cannot_become_markup(self):
        data = copy.deepcopy(EXAMPLE)
        data['pages'][0]['title'] = data['pages'][0]['blocks'][0]['events'][0][1] = '<script>x</script>'
        page = rp.html(data)
        self.assertNotIn('<script>', page)
        self.assertNotRegex(page, r'(src|href)=|url\((?!data:)')

    def test_chart_without_source_is_refused(self):
        data = copy.deepcopy(EXAMPLE)
        del data['pages'][1]['blocks'][1]['source']
        with self.assertRaisesRegex(rp.DataError, 'source'):
            rp.html(data)

    def test_single_event_is_no_timeline(self):
        with self.assertRaises(rp.DataError):
            rp.timeline(rp.Doc(EXAMPLE), {'events': [['2030-06-07', 'A', '7 June', 'main']]}, '')

    def test_bar_shares(self):
        items = [b for p in EXAMPLE['pages'] for b in p['blocks'] if b['kind'] == 'work']
        self.assertIn('width:60.0%', rp.work(rp.Doc(EXAMPLE), items[0], ''))

    def test_example_builds_or_falls_back(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'x.pdf'
            problems = rp.build(EXAMPLE, target)
            if problems is None:
                self.assertTrue(target.with_suffix('.html').is_file())
            else:
                self.assertEqual(problems, [])
                self.assertTrue(target.read_bytes().startswith(b'%PDF'))


if __name__ == '__main__':
    unittest.main()
