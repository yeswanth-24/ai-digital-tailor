import 'package:flutter/material.dart';

import '../application/capture_flow.dart';
import '../core/api_client.dart';
import 'capture_screen.dart';

class SetupScreen extends StatefulWidget {
  const SetupScreen({super.key});

  @override
  State<SetupScreen> createState() => _SetupScreenState();
}

class _SetupScreenState extends State<SetupScreen> {
  final _height = TextEditingController();
  final _server = TextEditingController(text: 'http://192.168.1.10:8000');
  String? _status;

  Future<void> _start() async {
    final h = double.tryParse(_height.text);
    if (h == null || h < 120 || h > 230) {
      setState(() => _status = 'Enter a height between 120 and 230 cm');
      return;
    }
    final api = ApiClient(_server.text.trim());
    setState(() => _status = 'Checking server…');
    if (!await api.health()) {
      setState(() => _status =
          'Cannot reach the backend. Is it running, and is your phone on the same network?');
      return;
    }
    final flow = CaptureFlow()..start(h);
    if (!mounted) return;
    Navigator.push(context,
        MaterialPageRoute(builder: (_) => CaptureScreen(flow: flow, api: api)));
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('AI Digital Tailor')),
        body: Padding(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              TextField(
                controller: _height,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(
                    labelText: 'Your height (cm)', border: OutlineInputBorder()),
              ),
              const SizedBox(height: 14),
              TextField(
                controller: _server,
                decoration: const InputDecoration(
                    labelText: 'Backend URL', border: OutlineInputBorder()),
              ),
              const SizedBox(height: 20),
              FilledButton(onPressed: _start, child: const Text('Start guided capture')),
              if (_status != null)
                Padding(
                  padding: const EdgeInsets.only(top: 14),
                  child: Text(_status!, style: const TextStyle(color: Colors.amber)),
                ),
            ],
          ),
        ),
      );
}
