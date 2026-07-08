import 'dart:convert';

import 'package:digital_tailor_mobile/domain/models.dart';
import 'package:flutter_test/flutter_test.dart';

const sample = '''
{
  "measurements": {"height_cm": 175.0, "shoulder_width_cm": 42.0,
    "arm_length_cm": 57.8, "torso_length_cm": 52.5, "inseam_cm": 86.4,
    "chest_circumference_cm": 97.1, "waist_circumference_cm": 82.5,
    "hip_circumference_cm": 100.3},
  "recommendations": [],
  "fit_prediction": {"size": "M", "confidence": 0.53,
    "probabilities": {"XS": 0.0, "S": 0.2, "M": 0.53, "L": 0.25, "XL": 0.02, "XXL": 0.0},
    "note": "Between sizes S and M — choose by fit preference."},
  "quality": {"ok": true, "issues": [], "score": 1.0},
  "views_used": ["front", "side"]
}
''';

void main() {
  test('MeasureResult parses the full backend payload', () {
    final r = MeasureResult.fromJson(jsonDecode(sample));
    expect(r.measurements.chestCm, 97.1);
    expect(r.measurements.display['Hips'], 100.3);
    expect(r.fitPrediction.size, 'M');
    expect(r.fitPrediction.probabilities['M'], 0.53);
    expect(r.fitPrediction.note, contains('Between sizes'));
    expect(r.quality.ok, isTrue);
    expect(r.viewsUsed, ['front', 'side']);
  });

  test('FitPrediction tolerates missing note', () {
    final f = FitPrediction.fromJson({
      'size': 'L', 'confidence': 0.8,
      'probabilities': {'L': 0.8, 'M': 0.2}
    });
    expect(f.note, isNull);
    expect(f.confidence, 0.8);
  });

  test('QualityReport parses issues', () {
    final q = QualityReport.fromJson({
      'ok': false, 'issues': ['Move to the centre of the frame.'], 'score': 0.75
    });
    expect(q.ok, isFalse);
    expect(q.issues.single, contains('centre'));
  });
}
