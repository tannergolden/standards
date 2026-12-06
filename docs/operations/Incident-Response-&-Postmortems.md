<!--
title: '🚒 INCIDENT RESPONSE & POSTMORTEMS'
description: 'How every repository on this account declares, runs and closes an incident, then learns from it in a blameless postmortem. Read it when something breaks, and before anything does.'
type: standard
keywords: [incident management, incident commander, severity levels, outage, blameless postmortem, runbook, on-call, after-action review]
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🚒 INCIDENT RESPONSE & POSTMORTEMS

<a name="top"></a>

**What to do from the moment something breaks to its last follow-up.**

_Stop the harm first, then fix the system, not the people._

</div>

---

## 💡 What It Covers

**Handling an incident has two parts: a response that stops the harm, and a postmortem, a written
review that turns the incident into fixes.** This standard sets both, from the first sign of
trouble to the last action item.

It binds every repository on this account. A repository's own documents may set another rule for
its own files, and theirs then wins. Most incidents strike where something runs or ships, but a
stolen token can cause one in any repository.

It works the same for one maintainer and for a team: one person may hold every role, and the roles
split as more people join. Detection belongs to [Observability](Observability.md), rolling back a
release to [Releases & Versioning](../distribution/Releases-&-Versioning.md), and error budgets to
[Performance & Reliability](Performance-&-Reliability.md).

---

## 🚨 What Counts As An Incident

**An incident is an unplanned event that breaks or degrades what a repository runs or ships, or
threatens its users' data or security.** It needs a response before any other work. A fault that
can wait for planned work is a bug: it gets an issue, with the priority
[Repository Labels](../references/Repository-Labels.md) sets.

### Severity Levels

**Severity measures the harm to users and their data, and sets the response.** Give an incident the
level of its worst impact so far:

| Level              | Means                                                                              | Examples                                                                                                                                                                     | Response                                                                                                                                           |
| :----------------- | :--------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------- |
| **SEV-1** Critical | Most users cannot use it, or their data or security is at risk                     | The service is down for everyone. Data is lost or corrupted. A leaked secret or a vulnerability is being exploited. A release breaks every install                           | Drop all other work and declare at once. Update at least every 30 minutes. Write a postmortem                                                      |
| **SEV-2** Major    | A main feature fails or is badly degraded for some users, with no good workaround  | Requests fail in one region or on one platform. Some users cannot sign in. A release breaks one upgrade path. The alerts or backups that would catch a worse failure stopped | Start at once and declare. Update at least every hour. Write a postmortem                                                                          |
| **SEV-3** Minor    | Part of it is degraded but a workaround exists, or a fault could grow into a SEV-2 | A secondary feature fails. Pages load slower than their objective. A scheduled job failed but will retry. A service has lost its spare capacity                              | Work on it before planned work, in working hours. Update when its status changes. Write a postmortem if [a trigger](#when-one-is-required) applies |

- **When unsure between two levels, choose the higher one**, and lower it later. The middle of an
  incident is no time to debate severity.
- **Change the level as the impact changes**, and record each change in the timeline.
- **The higher the level, the bolder the mitigation it justifies**, such as taking a feature
  offline to protect data.
- **A repository that runs a service makes the levels concrete** in its own documents. It uses
  numbers taken from its objectives, such as the share of requests failing.

---

## 👥 Roles

The roles come from the Incident Command System, which firefighters built to run emergencies and
which software teams adopted. Each role is a job, not a person:

- **Incident commander**: leads the response and holds its overall state. They set the severity,
  hand out the other roles, decide what to try next and keep the incident's issue current.
- **Operations lead**: mitigates, which means stopping or limiting the harm, then fixes. They are
  the only person who changes the system during the incident.
- **Communications lead**: keeps users and others affected informed, at the interval the severity
  sets, and answers their questions so responders can work.
- **Scribe**: keeps the timeline of what was seen, decided and done, and when.

**One person may hold all four.** Whoever declares the incident is its commander. The commander
holds every role not handed to someone else, so a maintainer working alone holds them all. When a
second person joins, the commander hands them either command or operations, and keeps the other.
The other roles go out as more people arrive.

**Everyone else takes tasks from the commander**, reports what they find, and changes nothing on
their own. A well-meant change that nobody coordinated can turn a bad incident into a worse one.

---

## 🧯 Responding

### Declare Early

**Declare an incident the moment any of these is true:**

- Users can see it.
- Data or security is at risk.
- Fixing it needs someone else: another person, team or provider.
- An hour of focused work has not fixed it.

**When unsure, declare.** Closing a false alarm costs little, while organizing a response hours
into a growing problem costs a lot. To declare one:

1. **Open an issue** in the affected repository, titled `Incident: <what users see>`, and pin it
   while the incident is open, so users find it. A security incident never gets a public issue, as
   [Security Incidents & Data Breaches](#-security-incidents--data-breaches) sets out.
2. **Set its severity and its commander**: you, until you hand command to someone else.
3. **Make the issue's description the incident's current state**: its status, severity, roles,
   impact, exit criteria and the time of the next update. Keep it current as anything changes.

The issue is the incident's one home. Responders may talk in a chat or a call, but every decision
lands in the issue.

### Mitigate First

**Stop the harm first, and find the cause after.** Users care that the errors stop, not that you
understand why. To mitigate, you need to know where the problem is, not what caused it.

Reach first for a way back that works whatever the cause:

- Roll back the release that started it.
- Switch the feature off with its flag, or revert the configuration change.
- Move traffic away from a failing region or provider, or add capacity.
- Block the traffic that does the harm.

**Fix forward only when no way back exists, or going back would do more harm.**
[Releases & Versioning](../distribution/Releases-&-Versioning.md) sets out how a release is rolled
back and how a hotfix ships. While you mitigate:

- **Keep the evidence**: copy logs and take snapshots before you restart, rebuild or delete
  anything the investigation may need.
- **Record every change made by hand**, such as a setting or a flag, so each can be undone or made
  permanent in code afterward.

### Communicate On A Set Rhythm

**Tell people early and often.** Until they hear otherwise, people assume nothing is being done,
and that the incident goes on.

- **Post the first update as you declare**: what users see, that someone is working on it, and
  when the next update will come.
- **Then update at least as often as the severity sets**, and whenever the impact changes.
- **Give the time of the next update in each one**, with its time zone, such as "next update by
  3:30 pm UTC". When nothing has changed, say what is being tried or give a workaround, rather
  than repeating the last update.
- **Lead with the impact, in plain words**: what users see and what they can do about it. Leave
  out guesses about the cause, since first suspicions are often wrong.
- **Post where users look**: the incident's issue, and any status page or channel the
  repository's users follow. When unsure whether to tell users, tell them.
- **End with a final update** as the incident closes: what was restored, anything users must do,
  and that a postmortem will follow.

### Keep A Timeline

**The scribe records each thing seen, decided and done as it happens.** Each entry has its time in
UTC and a link to its evidence, such as a graph, a log, a commit or a pull request. Comments on the
incident's issue make a good timeline, since each carries its own time. The timeline marks:

- when the impact began, which may be well before anyone noticed;
- when and how it was detected, and when the incident was declared;
- each change of severity, and of who holds each role;
- each mitigation tried, and what it did;
- when the impact ended, and when the incident closed.

It also lists the tasks left for later, so none is lost when the response ends.

### Hand Off Cleanly

- **Plan the next commander before this one tires.** A long incident needs fresh people, and a
  tired commander makes poor calls.
- **Bring the issue's state up to date first**, so the next commander starts from the record, not
  from memory.
- **Hand off out loud**: say "You are the incident commander", and wait until they confirm. Then
  post the handoff in the issue, so everyone knows who leads. Hand off every other role the same
  way.
- **Ask for help the moment you feel overwhelmed**, by handing off a role or bringing someone in.
- **If you are alone and must stop**, mitigate as far as is safe, then post the state and when you
  will be back.

### Close When The Fix Holds

**Set exit criteria as you declare**: what healthy looks like, such as errors back within their
objective, or a failed job running clean. Close only once they have held, for at least 30 minutes
of normal service, or until the next successful run of a job that failed. A fix nobody watched has
not been checked. Then, in order:

1. Undo each change made by hand, or open an issue to make it permanent.
2. Set the final severity.
3. Post the final update.
4. Name the postmortem's owner, if [one is required](#when-one-is-required).
5. Close and unpin the incident's issue.

---

## 🔐 Security Incidents & Data Breaches

**A security incident threatens the confidentiality, integrity or availability of code, systems or
data, or breaks a security policy.** Examples are a leaked secret used in ways you cannot account
for, an exploited vulnerability, and a compromised account, token, workflow or dependency. It
follows the response above, with these differences:

- **Keep it private.** Work it where only responders can read, never in a public issue, until the
  fix ships. [Security & Secrets](Security-&-Secrets.md) sets out how a leaked secret is revoked
  and a vulnerability fixed in private. The security policy in the account's
  [`.github` repository](https://github.com/tannergolden/.github) says how to report one.
- **Contain it before you restore.** Revoke what leaked and close the way in first, and keep a copy
  of anything compromised before you replace it. Then check that what you restore is clean, or you
  restore the attacker's access with it.
- **Follow [Privacy & Data Handling](Privacy-&-Data-Handling.md) the moment personal data may have
  been exposed.** It owns who must be told and by when. A legal deadline can run from when you
  became aware, so record that time in the timeline.
- **Publish the postmortem only after the fix ships** and any security advisory is public.

---

## 📝 Postmortems

**A postmortem is the written record of an incident**: its impact, the response, what contributed to
it and what will keep it from happening again. It exists to learn, never to punish.

### When One Is Required

Every SEV-1 and SEV-2 needs one, even one that proves smaller than declared, and so does every
security incident. So does any incident that:

- lost data of any kind;
- was found by a person before monitoring found it;
- spent more than a fifth of a service's error budget for its window;
- repeated an earlier incident;
- anyone involved asks to have reviewed.

Any other incident closes with a few lines in its issue on what to change.

### Without Blame

**A postmortem looks for what in the system let the failure happen, never for someone to blame.**
It assumes everyone acted in good faith on what they knew at the time. Where failure brings blame,
people stop reporting it, and the same failure returns. So:

- **Describe conditions, not culprits**: "the deploy ran with no confirmation step", not "they
  deployed the wrong build". Name roles rather than people wherever an action went wrong.
- **Never stop at human error.** A mistake that mattered points to a missing safeguard, test or
  check, and that is the finding.
- **Ask what and how, not who or why.** A "why" question asks a person to defend themselves.
- **Keep to the facts**, with numbers, or an estimate and its basis. Leave out judgments and
  dramatic words.
- **Keep what happened apart from what should change**: the timeline holds events, and the action
  items hold fixes.

### Owned And Written Within A Week

- **Give it one owner and many contributors.** The commander names the owner before the incident
  closes, and everyone who responded adds what they saw. Owning it says nothing about blame.
- **Start it the day the incident closes**, from the incident's timeline, while memory is fresh.
- **Merge it, reviewed, within five working days of the close.** Details fade every day it waits,
  and the people affected fill the silence with guesses of their own.

### Reviewed Before It Merges

A postmortem is reviewed in its pull request, as
[Pull Requests & Code Reviews](../distribution/Pull-Requests-&-Code-Reviews.md) sets out. A
maintainer working alone checks it against the same questions before merging:

- Is the impact complete, with numbers?
- Do the contributing factors reach past the trigger, to why the system let it through?
- Does each action item change the system, with an owner, a due date and an issue? Does at least
  one keep the incident from happening again?
- Is it blameless and factual?
- Is it free of secrets and personal data?
- Have the people affected heard the outcome?

### Stored As A Record

- **In `docs/postmortems/`**, in the repository where the incident happened, named
  `<YYYY-MM-DD>-<Title>.md` for the day it began in UTC, such as
  `2026-12-06-Sign-In-Failed-For-Every-User.md`. The folder then lists incidents in order.
- **As a `record`**, with the
  [frontmatter](../technical/Document-Styling-&-Formatting.md#-frontmatter-metadata) every
  document carries, and two fields of its own:
  - `status`: `Draft` while its pull request is open, `Reviewed` as the last change before it
    merges, and `Closed` once its last action item closes.
  - `severity`: the incident's final severity.
- **Shared as widely as is safe.** Saying openly what went wrong, and what will change, rebuilds
  the trust an incident costs.
- **Linked both ways to any decision it leads to**, which gets a record of its own, as
  [Design & Architecture Decisions](../technical/Design-&-Architecture-Decisions.md) sets out.

> [!WARNING]
> A postmortem in a public repository is public. Never put a secret, personal data or a flaw that
> is not yet fixed in one.

### The Skeleton

Copy this into `docs/postmortems/`, and replace every placeholder. Each action item's type is
`prevent`, `detect`, `mitigate` or `process`: it stops a repeat, finds one sooner, shrinks its harm
or improves the response.

```markdown
<!--
title: '🚒 POSTMORTEM: <WHAT USERS SAW, IN CAPITALS>'
description: '<What failed, for whom and for how long.> Read it before you change <the part that failed>.'
type: record
status: 'Draft'
severity: '<SEV-1, SEV-2 or SEV-3>'
-->

<!-- markdownlint-disable MD041 -->

<div align="center">

# 🚒 POSTMORTEM: <WHAT USERS SAW, IN CAPITALS>

<a name="top"></a>

**<What failed, for whom and for how long, in one sentence.>**

_<The lesson, in fewer words.>_

</div>

---

## 💡 Summary

<What users saw, what caused it, and how it was mitigated and fixed, in a few sentences.>

- **Severity**: <SEV-1, SEV-2 or SEV-3>, at its worst.
- **Duration**: from <2:05 pm> to <3:10 pm> UTC on <6 December 2026>.
- **Detected**: at <2:11 pm> UTC, by <an alert, a user's report or a person>.
- **Mitigated**: at <2:40 pm> UTC, by <the action that stopped the harm>.

---

## 📉 Impact

<Who was affected, and how: users, requests, jobs or installs, with numbers or an estimate and its
basis. Any data lost or exposed. The support requests it caused, and anything users had to do.>

---

## 🕒 Timeline

All times are UTC, on <6 December 2026> unless a row says otherwise.

| Time      | Event                                               | Evidence             |
| :-------- | :-------------------------------------------------- | :------------------- |
| <1:58 pm> | <The change or condition that started it>           | <Link to the change> |
| <2:05 pm> | Impact begins: <what users saw>                     | <Link to the graph>  |
| <2:11 pm> | Detected by <an alert, a user's report or a person> | <Link to the alert>  |
| <2:15 pm> | Incident declared as <SEV-2>                        | <Link to the issue>  |
| <2:40 pm> | Mitigated by <the action>                           | <Link to the change> |
| <3:10 pm> | Impact ends: <what showed it>                       | <Link to the graph>  |
| <3:40 pm> | Incident closed: exit criteria held for 30 minutes  | <Link to the issue>  |

---

## 🔍 Contributing Factors

<The conditions that together let it happen: the trigger, and why the system let it reach users.
Say what, never who, and link the data behind each claim.>

---

## 🎓 Lessons Learned

### What Went Well

- <What helped, and should be kept.>

### What Went Badly

- <What slowed detection, mitigation or recovery.>

### Where We Got Lucky

- <What helped by chance, and must not be relied on next time.>

---

## 📋 Action Items

| Action item                                     | Type      | Owner   | Due                | Issue     |
| :---------------------------------------------- | :-------- | :------ | :----------------- | :-------- |
| <A specific change, with a state you can check> | <prevent> | <owner> | <20 December 2026> | <#number> |

---

## 🔗 See Also

- <The incident's issue, and the pull requests that mitigated and fixed it.>
- <Earlier postmortems of the same kind, and any decision record this one led to.>

The sources behind it:

- <The graphs, logs and reports that the timeline and the factors rest on.>

---

<div align="center">

**<A closing line that belongs to this incident alone.>**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
```

---

## ✅ Following Through

**A postmortem without action changes nothing for users.** Each action item:

- **Is an issue**, filed as a sub-issue of the incident's issue, so that issue gathers every action
  item. Its owner is assigned, its due date is in its description, and the postmortem's table
  links it.
- **Changes the system, not people**: a test, a check, an alert, a safeguard or a
  [runbook](#runbooks). Asking people to be more careful is not an action item.
- **Is specific enough to check**: "alert when sign-in errors pass 1% for five minutes", not
  "improve monitoring".
- **Has a due date.** The item that keeps a SEV-1 from happening again is due within 15 days of the
  incident, and a SEV-2's within 30. Any other item is due by the date its owner commits to in
  review.
- **Stays open until it works**: until its change merges and, for an alert or a mitigation, until
  a test has shown it working.
- **Is never dropped quietly.** An overdue item is finished, given a later date with the reason, or
  closed as not worth doing, with the reason in its issue.

Set the postmortem's `status` to `Closed` when its last action item closes. When an incident
repeats one whose action items are still open, those items go to the top of the work.

---

## 🔥 Drills & Runbooks

**The next response goes better when it was rehearsed and written down before it was needed.**

### Before Anything Breaks

Each repository that runs a service or publishes releases keeps, in its own documents:

- who responds, how to reach them, and at what hours;
- the providers it depends on, and where their support and status pages are;
- how to roll back a release and switch a feature off;
- its severity numbers, and its runbooks.

### Runbooks

**A runbook says how to handle one kind of failure**: how to spot it, mitigate it and check the fix
holds, and whom to contact. Google found that responders with a written playbook recovered about
three times faster than those who improvised.

- **One runbook to a failure**, in `docs/runbooks/`, written as a `guide`.
- **Linked from the alert** that fires for it, as [Observability](Observability.md) sets out.
- **Written or updated after each incident** that used one or needed one.

### Drills

**Practice the response when nothing is broken**, since the skill fades when it goes unused:

- **Replay a past incident** as a tabletop exercise. One person plays the system from its
  postmortem, and the rest respond as if it were real.
- **Break a test environment on purpose**, and respond with the real tools.
- **Run a risky planned change**, such as a data migration, as an incident, so the process stays
  familiar.
- **Rehearse each way back**, such as rolling back a release or restoring a backup.

Run a drill whenever a quarter passes without an incident, and before someone responds for the
first time. Write down what each drill showed, and fix it as you would an action item. In a team,
take a different role in each drill.

---

## 🔗 See Also

- [Guiding Principles](../introduction/Guiding-Principles.md): why failure is met with inquiry,
  not blame.
- [Observability](Observability.md): the alerts that should find an incident first.
- [Releases & Versioning](../distribution/Releases-&-Versioning.md): rolling a release back, and
  shipping a hotfix.
- [Performance & Reliability](Performance-&-Reliability.md): objectives and error budgets.
- [Security & Secrets](Security-&-Secrets.md): leaked secrets, vulnerability reports and
  disclosure.
- [Privacy & Data Handling](Privacy-&-Data-Handling.md): personal data, and who must hear of a
  breach.
- [Design & Architecture Decisions](../technical/Design-&-Architecture-Decisions.md): recording a
  decision a postmortem leads to.
- [Document Styling & Formatting](../technical/Document-Styling-&-Formatting.md): how a record is
  laid out.

The sources behind it:

- Google's Site Reliability Engineering book:
  [Managing Incidents](https://sre.google/sre-book/managing-incidents/),
  [Postmortem Culture: Learning From Failure](https://sre.google/sre-book/postmortem-culture/), the
  [Example Incident State Document](https://sre.google/sre-book/incident-document/) and
  [Example Postmortem](https://sre.google/sre-book/example-postmortem/), and the
  [Introduction](https://sre.google/sre-book/introduction/), on playbooks.
- Google's Site Reliability Workbook:
  [Incident Response](https://sre.google/workbook/incident-response/),
  [Postmortem Culture: Learning From Failure](https://sre.google/workbook/postmortem-culture/) and
  the [Example Error Budget Policy](https://sre.google/workbook/error-budget-policy/).
- PagerDuty's [Incident Response Guide](https://docs.pagerduty.com/ops-guides/incident-response-guide),
  including its
  [Severity Levels](https://docs.pagerduty.com/ops-guides/incident-response-guide/severity-levels),
  [Different Roles](https://docs.pagerduty.com/ops-guides/incident-response-guide/different-roles)
  and [Postmortem Process](https://docs.pagerduty.com/ops-guides/incident-response-guide/postmortem-process).
- PagerDuty's [Postmortem Best Practices](https://docs.pagerduty.com/ops-guides/postmortem-best-practices),
  and its guidance on
  [how often to update](https://docs.pagerduty.com/ops-guides/stakeholder-comms-guide/frequency).
- NIST's [SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): incident response
  recommendations, including security incidents and recovery.
- [Regulation (EU) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng), the GDPR, Article
  33: when the deadline to report a personal data breach starts.
- GitHub's documentation on
  [pinning an issue](https://docs.github.com/en/issues/tracking-your-work-with-issues/administering-issues/pinning-an-issue-to-your-repository)
  and [adding sub-issues](https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/adding-sub-issues).

---

<div align="center">

**Every incident leaves the system harder to break.**

[↑ Back to Top](#top)

<br />

Built with ❤️ by [@tannergolden](https://github.com/tannergolden).

</div>
