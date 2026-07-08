import 'package:digital_tailor_mobile/application/capture_flow.dart';
import 'package:flutter_test/flutter_test.dart';

List<List<int>> burst() => [
      [1, 2, 3],
      [4, 5, 6],
      [7, 8, 9]
    ];

void main() {
  test('rejects implausible height', () {
    expect(() => CaptureFlow().start(40), throwsArgumentError);
    expect(() => CaptureFlow().start(300), throwsArgumentError);
  });

  test('front cannot be skipped, side and back can', () {
    final f = CaptureFlow()..start(175);
    expect(f.canSkip, isFalse);
    expect(() => f.skipView(), throwsStateError);
    f.acceptBurst(burst());
    expect(f.current, PoseView.side);
    expect(f.canSkip, isTrue);
  });

  test('full flow reaches analyzing after back view', () {
    final f = CaptureFlow()..start(175);
    expect(f.acceptBurst(burst()), isFalse); // front -> side
    expect(f.acceptBurst(burst()), isFalse); // side -> back
    expect(f.acceptBurst(burst()), isTrue);  // back -> done
    expect(f.stage, FlowStage.analyzing);
    expect(f.frames[PoseView.front], isNotEmpty);
  });

  test('skipping optional views still completes', () {
    final f = CaptureFlow()..start(175);
    f.acceptBurst(burst());
    expect(f.skipView(), isFalse); // skip side
    expect(f.skipView(), isTrue);  // skip back -> done
    expect(f.frames[PoseView.side], isEmpty);
  });

  test('reset clears everything', () {
    final f = CaptureFlow()..start(175);
    f.acceptBurst(burst());
    f.reset();
    expect(f.stage, FlowStage.setup);
    expect(f.heightCm, isNull);
    expect(f.frames[PoseView.front], isEmpty);
  });

  test('empty burst rejected', () {
    final f = CaptureFlow()..start(175);
    expect(() => f.acceptBurst([]), throwsArgumentError);
  });
}
