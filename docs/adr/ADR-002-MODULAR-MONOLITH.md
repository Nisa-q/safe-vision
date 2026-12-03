# ADR-002 — Modular monolith and one Python distribution

Date: 2026-12-03.

Status: PROPOSED baseline. Separate extension + Python core, one package distribution, domain/ports/adapters, training separate optional deps. Alternative multi-package monorepo/microservices adds overhead; unstructured monolith harms model swaps. Use constructor injection, Protocol, minimal abstractions. Architecture tests protect boundaries. Revisit if packaging/independent releases actually needed. Evidence M0/M3. See 02/03.
