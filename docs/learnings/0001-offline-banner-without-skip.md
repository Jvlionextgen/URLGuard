# Offline banner claimed a skip that was never implemented

**Date**: 2026-12-26
**Status**: Resolved

## Problem

The UI showed an "Offline — verificações de rede foram ignoradas" banner whenever the device had no connectivity (shipped in PR #24), implying network checks were skipped. The actual behavior was different: `HttpNetworkChecker` ran regardless, so any `https://` URL analyzed offline produced a false `ssl_invalid` indicator (+30 score) because the TLS connection could not be established.

## What didn't work

- Shipping the UI claim (banner) and the behavior (skip) as separate changes — the banner merged while the skip was never implemented, and nothing tied the two together.
- Relying on manual testing to catch the divergence: an offline analysis "looks" fine in the UI (the banner is there), so the false SSL finding was easy to miss.

## What works

- Injecting the connectivity check into `HttpNetworkChecker.__init__` (`online: Callable[[], bool] = is_online`) so the offline branch is a pure function of its input and can be tested without real network state.
- An integration test (`TestHttpNetworkCheckerOffline`) that asserts `check()` returns no indicators when the injected check reports offline — the test encodes the claim the banner makes.

## Resolution

Commit `b7916b0` and PR #33.

## Lesson

A UI claim about what the app does deserves a test at the layer that implements it; otherwise the claim and the behavior can drift apart indefinitely.
