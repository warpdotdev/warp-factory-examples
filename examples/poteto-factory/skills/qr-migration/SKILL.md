---
name: qr-migration
description: Encode the complete real proposed factory YAML into a lossless QR PNG, decode it, and open a source-specific follow-up RFC. Use for the QR migration stage and its byte-equality evidence.
---

# Full-source QR migration

Read `demo-artifacts`. Receive the actual reviewed `proposal/factory.yaml`, source hash, current evidence, and unused QR budget.

1. Preserve YAML as the source of truth. Run `scripts/qr.py "$DEMO_DIR/proposal/factory.yaml" "$DEMO_DIR/factory.qr.png"` and save stdout as a unique `qr-roundtrip.json`.
2. The script compresses the complete bytes into a versioned envelope with a source hash. It uses indexed QR tiles in one PNG when needed and decodes the saved image before reporting equality.
3. Read the returned byte count, tile count, SHA-256, and equality result. Verify the source bytes did not change. Do not substitute a miniature config, truncated content, or a URL for the real definition.
4. Author RFC-420 explaining the actual migration, envelope format, measured size, decode result, source-retention decision, and follow-up linter/evaluation checks. This RFC is local proposal evidence, not an external issue.
5. Record `roundtrip` naming the saved JSON, include the PNG/RFC/results as artifacts and the exact proposed YAML as input, then select `spec_linter`.

Missing dependencies, failed decoding, mixed/incomplete/corrupt tiles, oversized input, or exhausted budget blocks the stage. Keep failure evidence. A successful encoding is not a reason to apply a factory or replace its checked-in YAML with an image.
