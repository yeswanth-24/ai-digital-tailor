import 'dart:async';
import 'dart:typed_data';

import 'package:camera/camera.dart';
import 'package:flutter/material.dart';

import '../application/capture_flow.dart';
import '../core/api_client.dart';
import 'results_screen.dart';

class CaptureScreen extends StatefulWidget {
  final CaptureFlow flow;
  final ApiClient api;
  const CaptureScreen({super.key, required this.flow, required this.api});

  @override
  State<CaptureScreen> createState() => _CaptureScreenState();
}

class _CaptureScreenState extends State<CaptureScreen> {
  CameraController? _cam;
  String _banner = '';
  bool _busy = false;
  int _countdown = 0;

  @override
  void initState() {
    super.initState();
    _init();
  }

  Future<void> _init() async {
    final cams = await availableCameras();
    final back = cams.firstWhere(
        (c) => c.lensDirection == CameraLensDirection.back,
        orElse: () => cams.first);
    _cam = CameraController(back, ResolutionPreset.high, enableAudio: false);
    await _cam!.initialize();
    setState(() => _banner = widget.flow.hint);
  }

  Future<Uint8List> _snap() async {
    final shot = await _cam!.takePicture();
    return shot.readAsBytes();
  }

  Future<void> _capture() async {
    setState(() => _busy = true);
    for (var n = 3; n > 0; n--) {
      setState(() => _countdown = n);
      await Future.delayed(const Duration(milliseconds: 800));
    }
    setState(() => _countdown = 0);

    final burst = <Uint8List>[];
    for (var i = 0; i < 3; i++) {
      burst.add(await _snap());
      await Future.delayed(const Duration(milliseconds: 200));
    }

    // quality gate: check the middle frame, offer retake if the pose is bad
    try {
      final q = await widget.api.quality(burst[1]);
      if (!q.ok && mounted) {
        final retake = await showDialog<bool>(
          context: context,
          builder: (c) => AlertDialog(
            title: const Text('Pose check'),
            content: Text(q.issues.join('\n')),
            actions: [
              TextButton(onPressed: () => Navigator.pop(c, false), child: const Text('Use anyway')),
              FilledButton(onPressed: () => Navigator.pop(c, true), child: const Text('Retake')),
            ],
          ),
        );
        if (retake == true) {
          setState(() => _busy = false);
          return;
        }
      }
    } on ApiException catch (e) {
      _toast('Quality check failed: $e');
    }

    final done = widget.flow.acceptBurst(burst.map((b) => b.toList()).toList());
    if (done) {
      await _analyze();
    } else {
      setState(() {
        _banner = widget.flow.hint;
        _busy = false;
      });
    }
  }

  void _skip() {
    final done = widget.flow.skipView();
    if (done) {
      _analyze();
    } else {
      setState(() => _banner = widget.flow.hint);
    }
  }

  Future<void> _analyze() async {
    setState(() {
      _busy = true;
      _banner = 'Analyzing…';
    });
    List<Uint8List> bytes(PoseView v) =>
        widget.flow.frames[v]!.map((l) => Uint8List.fromList(l)).toList();
    try {
      final result = await widget.api.measure(
        heightCm: widget.flow.heightCm!,
        front: bytes(PoseView.front),
        side: bytes(PoseView.side),
        back: bytes(PoseView.back),
      );
      if (!mounted) return;
      Navigator.pushReplacement(
        context,
        MaterialPageRoute(
          builder: (_) => ResultsScreen(
            api: widget.api,
            flow: widget.flow,
            result: result,
          ),
        ),
      );
    } on ApiException catch (e) {
      _toast('Measurement failed: $e');
      setState(() => _busy = false);
    }
  }

  void _toast(String msg) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg)));
  }

  @override
  void dispose() {
    _cam?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final view = widget.flow.current.name;
    return Scaffold(
      appBar: AppBar(title: Text('Capture — $view view')),
      body: _cam == null || !_cam!.value.isInitialized
          ? const Center(child: CircularProgressIndicator())
          : Column(
              children: [
                Expanded(
                  child: Stack(
                    fit: StackFit.expand,
                    children: [
                      CameraPreview(_cam!),
                      if (_countdown > 0)
                        Center(
                          child: Text('$_countdown',
                              style: const TextStyle(
                                  fontSize: 96, fontWeight: FontWeight.bold)),
                        ),
                      Align(
                        alignment: Alignment.bottomCenter,
                        child: Container(
                          width: double.infinity,
                          color: Colors.black54,
                          padding: const EdgeInsets.all(12),
                          child: Text(_banner, textAlign: TextAlign.center),
                        ),
                      ),
                    ],
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.all(12),
                  child: Row(
                    children: [
                      Expanded(
                        child: FilledButton(
                          onPressed: _busy ? null : _capture,
                          child: Text(_busy ? 'Working…' : 'Capture'),
                        ),
                      ),
                      const SizedBox(width: 10),
                      if (widget.flow.canSkip)
                        OutlinedButton(
                            onPressed: _busy ? null : _skip,
                            child: const Text('Skip')),
                    ],
                  ),
                ),
              ],
            ),
    );
  }
}
