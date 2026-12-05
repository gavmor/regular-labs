import unittest
from rlvr_addition import reward, evaluate, make_splits, validate_splits, TrainingReward, evaluate_outputs


class AdditionTests(unittest.TestCase):
    def test_correct_answer(self):
        self.assertEqual(reward(10, 32, '42'), 1.0)
        self.assertTrue(evaluate(10, 32, '42'))

    def test_split_and_leakage(self):
        train, heldout = make_splits()
        self.assertEqual((len(train), len(heldout)), (256, 64))
        validate_splits(train, heldout)
        with self.assertRaises(ValueError):
            validate_splits(train, [dict(train[0])])

    def test_adversarial(self):
        for value in ['43', 'answer 42', '42 43', '42\n43', '042', '+42', '٤٢', '4+38', '', '4', '42\x00', '42' * 5000, b'42']:
            with self.subTest(value=value):
                self.assertEqual(reward(10, 32, value), 0.0)
                self.assertFalse(evaluate(10, 32, value))
        for value in ['42', '42\n', '\t42\r']:
            self.assertEqual(reward(10, 32, value), 1.0)
            self.assertTrue(evaluate(10, 32, value))

    def test_training_guard_and_evaluation(self):
        train, heldout = make_splits()
        guarded = TrainingReward(train, heldout)
        row = train[0]
        self.assertEqual(guarded(row['a'], row['b'], str(row['a'] + row['b'])), 1.0)
        row = heldout[0]
        with self.assertRaises(ValueError):
            guarded(row['a'], row['b'], str(row['a'] + row['b']))
        outputs = [{'a': r['a'], 'b': r['b'], 'completion': str(r['a'] + r['b']), 'truncated': False} for r in heldout]
        self.assertEqual(evaluate_outputs(heldout, outputs)['correct'], 64)
        with self.assertRaises(ValueError):
            evaluate_outputs(heldout, list(reversed(outputs)))
        outputs[0]['completion'] = 'answer'
        self.assertEqual(evaluate_outputs(heldout, outputs)['malformed'], 1)
        with self.assertRaises(ValueError):
            evaluate_outputs(heldout, outputs[:-1])

    def test_truncation(self):
        self.assertEqual(reward(10, 32, '42', truncated=True), 0.0)
        self.assertFalse(evaluate(10, 32, '42', truncated=True))

if __name__ == '__main__':
    unittest.main()
