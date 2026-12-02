# Bradley

**A shared threat network for personal defense agents. This is a design published for comment.**

Bradley is a proposal for pooling what personal AI agents see. Agents would report scams as structured indicators: domains, phone numbers and file hashes. The network checks each report before anyone acts on it, and agents check their own users' accounts against the verified list. The design assumes some participants are hostile, and its threat model and open problems are published alongside it.

**Status:** design stage. Nothing described here is deployed or available to install.

## What's here

| Path | What it is |
| --- | --- |
| [`whitepaper/`](whitepaper/bradley-whitepaper-draft-0.1.md) | The design paper, Draft 0.1, published for comment |
| [`research/sybil-sim/`](research/sybil-sim/) | A reproducible first-pass simulation of trust-graph sybil resistance (white paper section 8.1) |

## How to take part

The most useful feedback right now is an attack on the design.

- **Discussions:** questions, ideas and general comments on the paper.
- **Issues:** a concrete attack or flaw in the design. Use the "Attack on the design" template.
- **Security reports:** anything that could harm people if made public. See [SECURITY.md](SECURITY.md).

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening anything.

## License

- Code (including the simulation): [Apache License 2.0](LICENSE)
- The white paper and other documentation: [Creative Commons Attribution 4.0](LICENSE-DOCS.md)

These licenses cover the files in this repository. They don't make any future Bradley software open source; that hasn't been decided.
