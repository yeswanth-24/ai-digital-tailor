/// HTTP client for the Digital Tailor backend.
library;

import 'dart:convert';
import 'dart:typed_data';

import 'package:http/http.dart' as http;

import '../domain/models.dart';

class ApiException implements Exception {
  final String message;
  ApiException(this.message);
  @override
  String toString() => message;
}

class ApiClient {
  final String baseUrl;
  final http.Client _client;

  ApiClient(this.baseUrl, {http.Client? client})
      : _client = client ?? http.Client();

  Uri _u(String path) => Uri.parse('$baseUrl$path');

  Future<bool> health() async {
    try {
      final r = await _client.get(_u('/health')).timeout(const Duration(seconds: 4));
      return r.statusCode == 200;
    } catch (_) {
      return false;
    }
  }

  Future<QualityReport> quality(Uint8List jpeg) async {
    final req = http.MultipartRequest('POST', _u('/quality'))
      ..files.add(http.MultipartFile.fromBytes('frame', jpeg, filename: 'f.jpg'));
    final res = await http.Response.fromStream(await _client.send(req));
    if (res.statusCode != 200) throw ApiException(_detail(res));
    return QualityReport.fromJson(jsonDecode(res.body));
  }

  Future<MeasureResult> measure({
    required double heightCm,
    required List<Uint8List> front,
    List<Uint8List> side = const [],
    List<Uint8List> back = const [],
  }) async {
    final req = http.MultipartRequest('POST', _u('/measure'))
      ..fields['height_cm'] = heightCm.toString();
    for (final (name, list) in [('front', front), ('side', side), ('back', back)]) {
      for (var i = 0; i < list.length; i++) {
        req.files.add(http.MultipartFile.fromBytes(name, list[i], filename: '$name$i.jpg'));
      }
    }
    final res = await http.Response.fromStream(await _client.send(req));
    if (res.statusCode != 200) throw ApiException(_detail(res));
    return MeasureResult.fromJson(jsonDecode(res.body));
  }

  Future<Uint8List> tryOn(Uint8List front, {String color = 'navy'}) async {
    final req = http.MultipartRequest('POST', _u('/tryon'))
      ..fields['color'] = color
      ..files.add(http.MultipartFile.fromBytes('front', front, filename: 'front.jpg'));
    final res = await http.Response.fromStream(await _client.send(req));
    if (res.statusCode != 200) throw ApiException(_detail(res));
    return res.bodyBytes;
  }

  Future<Uint8List> reconstruct({
    required double heightCm,
    required Uint8List front,
    Uint8List? side,
    Uint8List? back,
  }) async {
    final req = http.MultipartRequest('POST', _u('/reconstruct'))
      ..fields['height_cm'] = heightCm.toString()
      ..files.add(http.MultipartFile.fromBytes('front', front, filename: 'front.jpg'));
    if (side != null) {
      req.files.add(http.MultipartFile.fromBytes('side', side, filename: 'side.jpg'));
    }
    if (back != null) {
      req.files.add(http.MultipartFile.fromBytes('back', back, filename: 'back.jpg'));
    }
    final res = await http.Response.fromStream(await _client.send(req));
    if (res.statusCode != 200) throw ApiException(_detail(res));
    return res.bodyBytes;
  }

  static String _detail(http.Response res) {
    try {
      return jsonDecode(res.body)['detail'].toString();
    } catch (_) {
      return 'Server error (${res.statusCode})';
    }
  }
}
