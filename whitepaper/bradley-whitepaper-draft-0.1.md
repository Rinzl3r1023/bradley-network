# Bradley: A Shared Threat Network for Personal Defense Agents

Draft 0.1, December 2026. A design published for comment. Nothing described here is deployed.

## Abstract

Attackers now use AI to run scams at a speed and scale that individual people, and single vendors, struggle to match. We propose Bradley, a shared threat network for personal defense agents. Agents report the scams they encounter as structured indicators: domains, phone numbers and file hashes. The network quarantines and checks each report. Contributor reports are published only after independent reporters corroborate them, and licensed feeds and vetted organizations enter through separate paths that can only trigger warnings. Agents then check their own users' accounts against the verified list.

The design assumes some participants are hostile. Its core rules: the crowd may report threats, but only signed playbooks decide what to do about them. The network shares indicators, never raw messages. Warnings travel fast, while any action on an account waits for a human signature. The network never holds access to anyone's accounts.

This paper describes the design and its threat model. It is published as a draft for comment, and it states its open problems plainly, including a first-pass simulation in which our sybil defenses did not meet their own bar.

## 1. The problem

Phishing campaigns move fast. One large measurement study, of phishing aimed at a major financial brand, recorded 4.8 million victims visiting phishing pages over a year. It found that the average campaign ran about 21 hours from start to its last victim [1]. Generative AI makes lures cheaper to write, translate and personalize, so attackers can run more campaigns and vary each one.

Defenses today mostly come from single vendors, each with its own view of what's malicious. Browsers and security suites already block many known-bad links. Personal AI agents are now arriving that read people's email and act on their behalf. Each agent sees a small slice of attacks. Security vendors pool signals within their own products. We're proposing a shared pool that agents from different makers could contribute to, with every rule published.

Pooling them is the obvious move, and it's also dangerous. A shared list that agents act on is a target: whoever can write to it can steer every agent that reads it. Most of this paper is about that danger.

## 2. Design goals and non-goals

**Goals**

1. **Pool observations from many agents** so a threat seen by one can be checked for all.
2. **Assume hostile participants.** No single reporter, organization or stolen online key should be able to make agents act against their users. The offline signing key is the exception, and its custody is listed as an open problem in section 8.
3. **Keep account access with the user.** The network holds intelligence. Agents on the user's side hold permissions.
4. **Share as little personal data as possible.** Indicators only, never message contents.
5. **Be honest about speed.** Warnings should be fast. Actions should be safe, even if that makes them slower.

**Non-goals for this draft**

- Decentralization. At launch, one operator runs the base layer, signs playbooks and holds the keys. We describe that plainly rather than claim otherwise.
- Detecting new, never-seen lures on a user's device. A shared list only knows what has been reported.
- Protecting channels the platforms don't expose to apps, such as many text and messaging channels.
- Any token or monetary reward for contributors.

## 3. Architecture

Bradley separates a small base layer from the applications built on it. The base layer decides which reported threats are real and distributes that verdict. It consists of a threat ledger, intake and trust rules, signing, and a connector that agents call. Applications, such as a guardian agent, a browser extension or a business dashboard, deliver warnings and act on users' accounts within limits the user sets.

```mermaid
flowchart LR
    G["Guardian agent<br/>on the user's side<br/>holds permissions"] <--> C["Connector<br/>per-agent keys<br/>rate-limited lookups"]
    C --> I["Intake<br/>quarantine, checks<br/>corroboration"]
    I --> L["Threat ledger<br/>indicators only<br/>confidence scores"]
    L -- "verified feed and retractions" --> C
    G -- "acts, by tier" --> A["User's accounts<br/>email, logins, apps"]
    S["Signed links<br/>alerts fast, actions daily"] -- "two-speed signing" --> C
```

*Figure 1. Agents hold the permissions; the network holds only intelligence. Reports pass through intake before anything reaches the ledger. Only verified signals return to agents, and agents act on accounts only on the user's side, using signed links.*

Each source of data enters through a defined class, with a cap on what it can trigger. Wider, more open paths come with tighter caps:

| Source class | Path into the ledger | Highest tier it can trigger |
| --- | --- | --- |
| Licensed seed feeds | Direct import under a written license | Warn only |
| Contributor nodes | Quarantine, then independent corroboration | Reversible containment, after an offline human signature |
| Trusted organizations | Proposed: one report plus a clean automated pass, under a written vetting test | Warn only until that test exists |
| Install tips from end users | Counted in aggregate; never published alone | None: tips only prompt investigation |
| Partner applications | Read the feed only | None |
| Retractions | Signed with the same key class as the signal they undo | Same as the signal |

Each ledger record holds a normalized indicator, the attack technique, when it was first seen, its scope, a confidence score, the reporter's key and reputation, a status (quarantined, corroborated, verified or retracted), and a reference to a signed playbook. A mitigation is never free text.

Agents use five calls: fetch the verified feed and retractions since their last check, look up a single indicator (rate-limited), submit a structured report (it lands in quarantine), report whether a signal held up, and fetch a signed playbook.

## 4. Intake and trust

No single contributor report reaches an agent. Contributor reports pass through six stages. Licensed feeds and vetted organizations take the limited paths in section 3, which can only trigger warnings.

1. **Indicators only.** Reports carry normalized domains, phone numbers and hashes, never raw messages, which contain victims' data and can carry instructions aimed at AI agents. Strings that are themselves prompt-injection attempts are shared only as hashes. Indicators that belong to people, such as a spoofed phone number owned by an innocent party, can only trigger a warning and are kept for a limited time.
2. **Quarantine.** New reports are visible only to verification workers.
3. **Automated checks can block, never confirm.** Abuse lists, domain age and certificate data can stop a report. Finding nothing never counts in a report's favor.
4. **Corroboration.** A signal needs K independent, reputation-weighted reporters. Only indicators not already public earn credit, so reputation can't be farmed by re-reporting known threats.
5. **Publication with confidence.** Confidence decays over time and moves with outcome reports, which are weighted and capped like reports.
6. **Retraction.** Any signal can be withdrawn, and agents undo reversible actions taken on it.

**Reputation.** New reporters start with zero weight, earn it slowly and lose it quickly. There is no paid route to trust. A trust-graph signal in the style of SybilRank [2] ranks reporters by how trust flows from known-good seeds through vouches. Section 8 shows where this works and where it doesn't.

**Protected domains.** The crowd cannot push banks, major email providers or government domains beyond a warning. Alert and one-time-code senders for financial institutions are never quarantined automatically.

## 5. Signing, alerts and retractions

Bradley signs the link between an indicator and a playbook, not just the playbook. Without that, an attacker who can edit the ledger could point ordinary indicators at a genuine playbook and trigger it everywhere. Signing every link by hand is too slow for a live feed, so the design uses two speeds:

1. **Warnings are signed online,** with a separate key. Agents accept that key only on warning-level links, and agents themselves cap how many new warnings they accept per hour, so neither limit depends on a server a thief might control.
2. **Actions are signed offline** by a person, in a daily batch small enough to actually review. Agents reject any action link the offline key didn't sign.
3. **Retractions use the same key class as the signal they undo.** Warnings can be withdrawn quickly. Withdrawing an action needs the offline key.
4. **Alerts use fixed wording only.** For example, "This link matches a reported scam." The indicator is shown as plain text that can't be clicked, and only that fixed wording is trusted. The indicator itself comes from a report and may have been chosen by an attacker.
5. **Warnings about protected domains always need the offline key.**
6. **Agent code enforces the user's tier limit,** independent of any signature.

Nodes sign reports with their own key pairs. Playbook keys are held offline. At launch one operator holds them, and threshold signing across several people is a goal, not yet in place. A way to revoke keys that the operator's servers can't suppress is not yet designed.

**What this trade costs.** A stolen online key could send false warnings. Worse, it could withdraw true warnings without anyone noticing. It could not trigger actions on accounts, because agents reject action links the offline key didn't sign. Speed is limited too. Given that the average campaign in the study cited above ran about 21 hours [1], next-day containment will usually arrive after the last victim. Warnings are the part designed to arrive in time, and whether they do is something to measure, not assume.

## 6. Guardians and action tiers

A guardian is the agent on the user's side. It runs where the user's credentials already live, and the network never receives them. A guardian is deterministic code: code matches signed links and takes actions, and a language model, if used at all, only writes the summary for the user. Summaries never repeat links or phone numbers taken from the user's inbox, because those are exactly what an attacker controls.

Each run, a guardian pulls new verified signals and retractions, checks the user's own accounts against them, verifies signatures, acts up to the user's chosen tier, reports outcomes, and briefs the user.

| Tier | Examples | How it runs |
| --- | --- | --- |
| 0 Observe | Flag an email, send an alert | Automatic |
| 1 Contain (reversible) | Quarantine an email, block a sender, revoke one suspicious session or app | Automatic, logged, with an undo link |
| 2 Disruptive | Sign out all sessions, rotate keys, remove a forwarding rule | The user confirms |
| 3 Destructive or financial | Change passwords, delete data, anything that moves money | The user acts. The guardian only prepares the steps |

Nothing in the feed can raise a guardian's tier. Only the user sets the ceiling.

## 7. Threat model

We assume attackers can create many identities, compromise some real participants, steal an online key, read the public feed, and write messages that reach users' inboxes. The table lists the main attacks and where each defense stands.

| Attack | Defense | Status |
| --- | --- | --- |
| Fake reporters (sybils) poison the feed | Zero starting weight, credit only for new indicators, trust-graph ranking, K independent reporters | **Open.** See section 8 |
| A crowd report tells agents to weaken security | Only signed playbooks act; crowd text is never executed | Addressed by design |
| Prompt injection through reports or the user's inbox | Indicators only; injection strings hashed; code acts and models only summarize | Addressed by design |
| Stolen online signing key | Warning-only key, hourly cap, fixed alert wording, offline key for protected domains | Partly addressed: false warnings remain possible |
| Ledger tampering on the operator's servers | Signed indicator-to-playbook links; agents verify signatures; tiers enforced in agent code | Partly addressed: depends on agents enforcing signatures and tiers |
| False reports to take down a legitimate site | New indicators warn only, protected domains, checks can block, appeal path | Partly addressed: the appeal path isn't designed yet |
| Bounty farming and fake victims | No bounties until a judge exists that can't be gamed | Open |
| Reading the feed to evade detection | Rate limits, delayed feed for new keys, no reply to tips | Partly accepted, as with any blocklist |
| Personal data in indicators | Normalization, warn-only for person-owned indicators, retention limits | Partly addressed |

"Addressed by design" means the design has an answer on paper, reviewed only through the project's own internal red-team process. None of it has been tested in a running system or reviewed independently. A malicious update to a browser extension is also open, until publishing controls are in place.

## 8. Open problems

We'd rather publish these than hide them. Comments on any of them are the most useful feedback we can get.

**8.1 Small sybil clusters.** We ran a first-pass simulation of trust-graph ranking on synthetic graphs. Honest networks had 30 to 1,000 members, shaped either as a "founder star" (one person vouches for almost everyone) or as a small world (about six ties each). An attacker compromised 1 to 3 real members, who vouched for fake accounts. A run counted as a breach when K fake accounts ranked high enough to carry weight.

- **Large fake farms** (50 accounts) were separated from honest members in nearly every run, in line with what SybilRank was designed to catch [2].
- **Small clusters sized to K** were not. With one compromised member, 31–51% of small-world runs were breaches, and 73–85% with three.
- **Raising K** helped but didn't reach our proposed bar of 1% or fewer breaches. In a 100-member small world with one compromised member, the breach rate fell from 47% at K=3 to 13% at K=12. Twelve independent reports of one new scam may also be more than an honest network that size can produce.
- **The founder-star shape held only at larger sizes.** At 100 members or more it never breached. At 30 members it breached in 11% and 32% of runs with two and three compromised members. Where it holds, that's because one person approves everyone. That person's key becomes the whole defense.

The simulation has clear limits: synthetic graphs, one implementation, our own cutoff, no reputation history, and no test of compromised real members reporting directly. Contributor reporting stays closed until a rerun on real vouch data meets the bar. The code is in this repository under [`research/sybil-sim/`](../research/sybil-sim/) so others can check and extend it.

**8.2 The remaining signing rules.** Two-speed signing and fixed alert wording are designed, but they haven't been reviewed against a working implementation. In particular, we don't yet know how users respond to a burst of false warnings.

**8.3 Rewarding contributors without rewarding fraud.** Paying for reports invites self-reported scams. Paying only when victims are protected invites fake victims. We don't yet have a judge that resists both, so there are no bounties.

**8.4 Consumer value.** Free tools already offer breach alerts and password checks. A useful consumer product needs to offer something those don't, and we haven't shown that yet.

**8.5 Channel access.** Many scams arrive by text, phone call and private message, where platforms limit what apps can see. How much of that a personal agent can lawfully observe is unresolved.

**8.6 One operator.** At launch one operator runs the base layer and holds the offline signing key. Whoever controls that key can sign action links. Spreading that key across several independent people, and a revocation path the operator can't block, are both unsolved.

## 9. Sustainability and incentives

A network like this costs money to run, and its incentives shape who shows up. Our current position:

- **Revenue would come from outside the contributor network:** businesses protecting staff, organizations sponsoring protection for their members, and API access to the verified feed once it has a measured track record.
- **Contributors earn reputation and access to the full feed.** Reputation points have no monetary value.
- **There is no token,** and none is planned without legal review.
- **Contributor reporting opens only** after the sybil problem in section 8.1 meets its bar.

## 10. Status and how to comment

Bradley is at the design stage. There is a concept web page and a reproducible simulation, and nothing else is deployed. Earlier prototype code exists but isn't part of this design.

The next steps are a read-only network seeded from licensed feeds, one guardian limited to warnings and reversible containment, and a small beta to measure false positives and time to warning. Each step has a stated gate that has to be met before the next begins. Contributor reporting doesn't open until the simulation passes on real data and an outside red team has tried to poison the feed.

We're looking for review from people who work on security, adversarial networks and AI agents. The most useful contributions right now are attacks on section 8.1 and on the signing rules in section 5. To comment, use [Discussions](https://github.com/Rinzl3r1023/bradley-network/discussions) for questions and ideas, or open an [issue](https://github.com/Rinzl3r1023/bradley-network/issues/new/choose) with the "Attack on the design" template.

## References

1. A. Oest, P. Zhang, B. Wardman, E. Nunes, J. Burgis, A. Zand, K. Thomas, A. Doupé, G.-J. Ahn. [Sunrise to Sunset: Analyzing the End-to-end Life Cycle and Effectiveness of Phishing Attacks at Scale](https://www.usenix.org/conference/usenixsecurity20/presentation/oest-sunrise). USENIX Security Symposium, 2020.
2. Q. Cao, M. Sirivianos, X. Yang, T. Pregueiro. [Aiding the Detection of Fake Accounts in Large Scale Social Online Services](https://www.usenix.org/conference/nsdi12/technical-sessions/presentation/cao). USENIX NSDI, 2012.

---

This paper is licensed under [CC BY 4.0](../LICENSE-DOCS.md).
