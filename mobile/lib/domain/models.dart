/// Domain models mirroring the FastAPI responses.
library;

class Measurements {
  final double heightCm, shoulderWidthCm, armLengthCm, torsoLengthCm,
      inseamCm, chestCm, waistCm, hipCm;

  const Measurements({
    required this.heightCm,
    required this.shoulderWidthCm,
    required this.armLengthCm,
    required this.torsoLengthCm,
    required this.inseamCm,
    required this.chestCm,
    required this.waistCm,
    required this.hipCm,
  });

  factory Measurements.fromJson(Map<String, dynamic> j) => Measurements(
        heightCm: (j['height_cm'] as num).toDouble(),
        shoulderWidthCm: (j['shoulder_width_cm'] as num).toDouble(),
        armLengthCm: (j['arm_length_cm'] as num).toDouble(),
        torsoLengthCm: (j['torso_length_cm'] as num).toDouble(),
        inseamCm: (j['inseam_cm'] as num).toDouble(),
        chestCm: (j['chest_circumference_cm'] as num).toDouble(),
        waistCm: (j['waist_circumference_cm'] as num).toDouble(),
        hipCm: (j['hip_circumference_cm'] as num).toDouble(),
      );

  Map<String, double> get display => {
        'Shoulder width': shoulderWidthCm,
        'Arm length': armLengthCm,
        'Torso length': torsoLengthCm,
        'Inseam': inseamCm,
        'Chest': chestCm,
        'Waist': waistCm,
        'Hips': hipCm,
      };
}

class FitPrediction {
  final String size;
  final double confidence;
  final Map<String, double> probabilities;
  final String? note;

  const FitPrediction({
    required this.size,
    required this.confidence,
    required this.probabilities,
    this.note,
  });

  factory FitPrediction.fromJson(Map<String, dynamic> j) => FitPrediction(
        size: j['size'] as String,
        confidence: (j['confidence'] as num).toDouble(),
        probabilities: (j['probabilities'] as Map<String, dynamic>)
            .map((k, v) => MapEntry(k, (v as num).toDouble())),
        note: j['note'] as String?,
      );
}

class QualityReport {
  final bool ok;
  final List<String> issues;
  final double score;

  const QualityReport({required this.ok, required this.issues, required this.score});

  factory QualityReport.fromJson(Map<String, dynamic> j) => QualityReport(
        ok: j['ok'] as bool,
        issues: (j['issues'] as List).cast<String>(),
        score: (j['score'] as num).toDouble(),
      );
}

class MeasureResult {
  final Measurements measurements;
  final FitPrediction fitPrediction;
  final QualityReport quality;
  final List<String> viewsUsed;

  const MeasureResult({
    required this.measurements,
    required this.fitPrediction,
    required this.quality,
    required this.viewsUsed,
  });

  factory MeasureResult.fromJson(Map<String, dynamic> j) => MeasureResult(
        measurements: Measurements.fromJson(j['measurements']),
        fitPrediction: FitPrediction.fromJson(j['fit_prediction']),
        quality: QualityReport.fromJson(j['quality']),
        viewsUsed: (j['views_used'] as List).cast<String>(),
      );
}
