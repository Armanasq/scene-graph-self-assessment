import csv
import json
import tempfile
import unittest
from pathlib import Path

from verify_results import SIGNS, auroc, verify


class VerificationTests(unittest.TestCase):
    def test_perfect_reverse_and_tied_ranking(self):
        self.assertEqual(auroc([1., 0.], [True, False]), 1.)
        self.assertEqual(auroc([0., 1.], [True, False]), 0.)
        self.assertEqual(auroc([1., 1.], [True, False]), .5)

    def test_invalid_scores_and_missing_class(self):
        for scores, labels in (([1.], [True]), ([float('nan'), 1.], [True, False]), ([1.], [True, False])):
            with self.assertRaises(ValueError):
                auroc(scores, labels)

    def test_saved_result_verification_and_mismatch(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'data').mkdir()
            (root / 'results').mkdir()
            rows = []
            objects = {}
            for i, correct in enumerate(('False', 'True')):
                rows.append(dict(uid=str(i), documented_label_correct_dominant=correct,
                                 gt_dominant_fraction=0.1 if i == 0 else 0.9,
                                 n_observations=2, track_span_frames=2, max_gap_keyframes=0, n_points=5))
                objects[str(i)] = {'class_votes': {'chair': 1.0}}
            with (root / 'data/per_object.csv').open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
                writer.writeheader()
                writer.writerows(rows)
            (root / 'data/lexi_sg_objects.json').write_text(json.dumps(objects))
            cell = dict(n=2, failures=1, **{s: [.5, 0., 1.] for s in SIGNS})
            result = dict(n_objects=2, n_multi_obs=2)
            for label in ('E1_wrong_label', 'E2_impure_segment'):
                for subset in ('all', 'multi_obs'):
                    result[f'{label}/{subset}'] = cell.copy()
            saved = root / 'results/results.json'
            saved.write_text(json.dumps(result))
            self.assertEqual(verify(root), 28)
            result['E1_wrong_label/all']['vote_agreement'] = [.8, 0., 1.]
            saved.write_text(json.dumps(result))
            with self.assertRaisesRegex(ValueError, 'AUROC mismatch'):
                verify(root)


if __name__ == '__main__':
    unittest.main()
