import 'dart:io';
import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:path_provider/path_provider.dart';
import 'package:share_plus/share_plus.dart';

import '../application/capture_flow.dart';
import '../core/api_client.dart';
import '../domain/models.dart';

class ResultsScreen extends StatefulWidget {
  final ApiClient api;
  final CaptureFlow flow;
  final MeasureResult result;
  const ResultsScreen(
      {super.key, required this.api, required this.flow, required this.result});

  @override
  State<ResultsScreen> createState() => _ResultsScreenState();
}

class _ResultsScreenState extends State<ResultsScreen> {
  Uint8List? _tryOn;
  bool _fetchingAvatar = false;

  Uint8List get _front =>
      Uint8List.fromList(widget.flow.frames[PoseView.front]!.first);

  @override
  void initState() {
    super.initState();
    widget.api.tryOn(_front).then((b) {
      if (mounted) setState(() => _tryOn = b);
    }).catchError((_) {});
  }

  Future<void> _downloadAvatar() async {
    setState(() => _fetchingAvatar = true);
    try {
      Uint8List? side, back;
      final s = widget.flow.frames[PoseView.side]!;
      final b = widget.flow.frames[PoseView.back]!;
      if (s.isNotEmpty) side = Uint8List.fromList(s.first);
      if (b.isNotEmpty) back = Uint8List.fromList(b.first);
      final zip = await widget.api.reconstruct(
          heightCm: widget.flow.heightCm!, front: _front, side: side, back: back);
      final dir = await getTemporaryDirectory();
      final file = File('${dir.path}/avatar.zip');
      await file.writeAsBytes(zip);
      await Share.shareXFiles([XFile(file.path)],
          text: 'My 3D body avatar from AI Digital Tailor');
    } on ApiException catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text('Avatar failed: $e')));
      }
    } finally {
      if (mounted) setState(() => _fetchingAvatar = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final r = widget.result;
    return Scaffold(
      appBar: AppBar(title: const Text('Your results')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          if (!r.quality.ok)
            Card(
              color: Colors.amber.shade900,
              child: Padding(
                padding: const EdgeInsets.all(12),
                child: Text('⚠ ${r.quality.issues.join(' ')}'),
              ),
            ),
          Text('Recommended size: ${r.fitPrediction.size}',
              style: Theme.of(context).textTheme.headlineSmall),
          if (r.fitPrediction.note != null) Text(r.fitPrediction.note!),
          const SizedBox(height: 8),
          ...r.fitPrediction.probabilities.entries.map((e) => Padding(
                padding: const EdgeInsets.symmetric(vertical: 2),
                child: Row(children: [
                  SizedBox(width: 42, child: Text(e.key)),
                  Expanded(
                    child: LinearProgressIndicator(
                        value: e.value, minHeight: 10),
                  ),
                  SizedBox(
                      width: 48,
                      child: Text(' ${(e.value * 100).toStringAsFixed(0)}%',
                          textAlign: TextAlign.right)),
                ]),
              )),
          const Divider(height: 28),
          ...r.measurements.display.entries.map((e) => ListTile(
                dense: true,
                title: Text(e.key),
                trailing: Text('${e.value.toStringAsFixed(1)} cm',
                    style: const TextStyle(fontWeight: FontWeight.bold)),
              )),
          const Divider(height: 28),
          Text('Try-on preview', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          _tryOn == null
              ? const Center(child: CircularProgressIndicator())
              : ClipRRect(
                  borderRadius: BorderRadius.circular(12),
                  child: Image.memory(_tryOn!)),
          const SizedBox(height: 16),
          FilledButton.icon(
            onPressed: _fetchingAvatar ? null : _downloadAvatar,
            icon: const Icon(Icons.threed_rotation),
            label: Text(_fetchingAvatar
                ? 'Building avatar…'
                : 'Get my 3D avatar (OBJ + skin tone)'),
          ),
          TextButton(
            onPressed: () => Navigator.popUntil(context, (r) => r.isFirst),
            child: const Text('Start over'),
          ),
        ],
      ),
    );
  }
}
