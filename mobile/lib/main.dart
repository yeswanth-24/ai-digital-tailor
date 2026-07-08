import 'package:flutter/material.dart';

import 'presentation/setup_screen.dart';

void main() => runApp(const TailorApp());

class TailorApp extends StatelessWidget {
  const TailorApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'AI Digital Tailor',
        theme: ThemeData(
          colorScheme: ColorScheme.fromSeed(
              seedColor: const Color(0xFF4F8EF7), brightness: Brightness.dark),
          useMaterial3: true,
        ),
        home: const SetupScreen(),
      );
}
