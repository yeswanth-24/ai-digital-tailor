/// Capture-session state machine, kept free of Flutter/camera imports so it
/// unit-tests as plain Dart.
library;

enum PoseView { front, side, back }

enum FlowStage { setup, capturing, reviewing, analyzing, results, error }

class CaptureFlow {
  FlowStage stage = FlowStage.setup;
  PoseView current = PoseView.front;
  final Map<PoseView, List<List<int>>> frames = {
    PoseView.front: [],
    PoseView.side: [],
    PoseView.back: [],
  };
  double? heightCm;
  String? errorMessage;

  static const hints = {
    PoseView.front: 'Face the camera, arms slightly out, feet visible',
    PoseView.side: 'Turn 90° — left side to the camera',
    PoseView.back: 'Turn away from the camera',
  };

  bool get canSkip => current != PoseView.front;

  String get hint => hints[current]!;

  void start(double height) {
    if (height < 120 || height > 230) {
      throw ArgumentError('Height must be between 120 and 230 cm');
    }
    heightCm = height;
    stage = FlowStage.capturing;
    current = PoseView.front;
  }

  /// Store a burst for the current view and advance. Returns true when all
  /// views are done and analysis should begin.
  bool acceptBurst(List<List<int>> burst) {
    if (burst.isEmpty) throw ArgumentError('Empty burst');
    frames[current] = burst;
    return _advance();
  }

  bool skipView() {
    if (!canSkip) throw StateError('Front view cannot be skipped');
    frames[current] = [];
    return _advance();
  }

  bool _advance() {
    if (current == PoseView.back) {
      stage = FlowStage.analyzing;
      return true;
    }
    current = PoseView.values[current.index + 1];
    return false;
  }

  void fail(String message) {
    errorMessage = message;
    stage = FlowStage.error;
  }

  void reset() {
    stage = FlowStage.setup;
    current = PoseView.front;
    errorMessage = null;
    heightCm = null;
    frames.updateAll((_, __) => []);
  }
}
