import 'dart:async';

import 'package:flutter/material.dart';
import 'package:just_audio/just_audio.dart';

class AudioPlayButton extends StatefulWidget {
  final Future<String?> Function() urlBuilder;
  final String label;
  final bool compact;
  const AudioPlayButton({
    super.key,
    required this.urlBuilder,
    this.label = 'Play',
    this.compact = false,
  });

  @override
  State<AudioPlayButton> createState() => _AudioPlayButtonState();
}

class _AudioPlayButtonState extends State<AudioPlayButton> {
  static AudioPlayer? _active;
  AudioPlayer? _player;
  StreamSubscription<PlayerState>? _subscription;
  bool _loading = false;
  bool _playing = false;
  String? _error;

  @override
  void dispose() {
    if (identical(_active, _player)) _active = null;
    _subscription?.cancel();
    _player?.dispose();
    super.dispose();
  }

  Future<void> _toggle() async {
    if (_loading) return;
    setState(() => _error = null);
    if (_playing) {
      await _player?.pause();
      return;
    }
    setState(() => _loading = true);
    try {
      final url = await widget.urlBuilder();
      if (!mounted) return;
      if (url == null || url.isEmpty) throw StateError('Audio unavailable');
      if (_active != null && !identical(_active, _player)) {
        await _active!.pause();
      }
      if (!mounted) return;
      if (_player == null) {
        _player = AudioPlayer();
        _subscription = _player!.playerStateStream.listen((state) {
          if (!mounted) return;
          setState(
            () => _playing =
                state.playing &&
                state.processingState != ProcessingState.completed,
          );
        });
      }
      _active = _player;
      await _player!.setUrl(url);
      if (!mounted) return;
      // play() completes when playback ends, so keep the UI responsive.
      unawaited(_play());
    } catch (_) {
      if (mounted) setState(() => _error = 'Audio unavailable');
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _play() async {
    try {
      if (_player?.processingState == ProcessingState.completed) {
        await _player!.seek(Duration.zero);
      }
      await _player!.play();
    } catch (_) {
      if (mounted) setState(() => _error = 'Audio unavailable');
    }
  }

  @override
  Widget build(BuildContext context) {
    final icon = _loading
        ? const SizedBox(
            width: 18,
            height: 18,
            child: CircularProgressIndicator(strokeWidth: 2),
          )
        : Icon(_playing ? Icons.pause_rounded : Icons.play_arrow_rounded);
    if (widget.compact) {
      return IconButton(
        onPressed: _loading ? null : _toggle,
        icon: icon,
        tooltip: _error ?? widget.label,
      );
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      mainAxisSize: MainAxisSize.min,
      children: [
        FilledButton.tonalIcon(
          onPressed: _loading ? null : _toggle,
          icon: icon,
          label: Text(_playing ? 'Pause' : widget.label),
        ),
        if (_error != null)
          Text(
            _error!,
            style: TextStyle(color: Theme.of(context).colorScheme.error),
          ),
      ],
    );
  }
}
