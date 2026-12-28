# Survey: a sender and a receiver with different priors

What is known about a message between two minds that do not share a model, for
the theory in [three priors](../../theory/08-three-priors.md) and the test in
[mismatched models](../../experiments/11-mismatched-models.md). Read on
2026-12-25. "Read" below means the paper itself; "abstract" means only that.

## In short

- **The question is not new.** Juba, Kalai, Khanna and Sudan asked it in 2011,
  with human language as the motive. Coding theory has answered it closely
  for one short message: the price of not knowing the receiver's prior.
- **The price is a logarithm.** If the two priors differ by at most a factor
  alpha on every message, about 2 log(alpha) extra bits remove every error,
  and about log(alpha) + log(1/error) bits leave a small, chosen error.
- **Relative entropy is the wrong answer here**, although it looks right. It is
  the price when the sender *knows* the receiver's prior, or when the receiver
  can answer. Braverman and Juba give this as a common mistake.
- **A sender need not know what the receiver knows** when a joint distribution
  is known and messages are long (Slepian and Wolf). What must be known is
  *how much* the receiver lacks.
- **People misjudge the third prior**, what they think the other knows, and
  listeners misjudge too.

## Compared

P is the sender's prior, Q the receiver's, H entropy in bits.

| Work | What each side knows | What is assumed shared | What is proved or measured | Cost beyond H(P) | About people? |
|---|---|---|---|---|---|
| Shannon's setting | both know P | everything | H(P), within 1 bit for each message | 0 | no |
| [Slepian and Wolf, 1973](https://doi.org/10.1109/TIT.1973.1055037) | sender: X. Receiver: Y. Sender does not see Y | the joint distribution of X and Y | long blocks of X reach H(X given Y) bits for each symbol, with vanishing error | none for not seeing Y | no |
| [Wyner and Ziv, 1976](https://doi.org/10.1109/TIT.1976.1055508) | the same, lossy | the joint distribution | the exact rate-distortion function. In general it is above the rate of a sender who sees Y; for Gaussian data and squared error it is equal | can be positive | no |
| [Juba, Kalai, Khanna and Sudan, 2011](https://dspace.mit.edu/handle/1721.1/62817) (read) | sender: P and alpha. Receiver: Q | a random dictionary, and that P and Q are alpha-close | an error-free code | at most 2 log(alpha) + 2 | a model of ambiguity in language; no data |
| [Haramaty and Sudan, 2012](https://arxiv.org/abs/1211.5718) (read) | the same | no random dictionary | deterministic codes exist, but the known ones depend on the number N of messages: O(H(P) + log alpha + log log N) | grows with N | asks if a dictionary can be independent of beliefs |
| [Golowich, 2017](https://arxiv.org/abs/1707.03132) (read) | the same | no random dictionary | better bounds on the graph coloring behind the deterministic problem | — | no |
| [Braverman and Juba, 2019](https://arxiv.org/abs/1811.08976) (read) | the same | a random dictionary | nearly tight price, with and without errors | no error: 2 log(alpha), up to terms in log log(alpha). Error e: log(alpha) + log(1/e) + 1 | motive only |
| [Ghazi, Komargodski, Kothari and Sudan, 2015](https://arxiv.org/abs/1504.04813) (read) | sender: x and f, an approximation of g. Receiver: y and g. Goal: g(x, y) | the distribution of x and y | k bits become O(k(1 + I(x; y))) at a constant extra error. Agreeing on one function first can cost far more | a constant factor when x and y are independent; at least about the square root of n in a bad case | motive only |
| [Goldreich, Juba and Sudan, 2012](https://dspace.mit.edu/handle/1721.1/79367) (abstract) | not even a shared language | a goal whose progress can be sensed | misunderstanding can be overcome when the user can *sense* progress to the goal | can be large | no |
| [Adler and Tang, 2026](https://arxiv.org/abs/2601.10678), and [their second paper](https://arxiv.org/abs/2612.14170) (read) | the same language model on two machines | a bound on the difference of the logits | exact decoding under the bound. The mismatch is numerical noise, not different knowledge | a small measured overhead | no |
| [Hu and Tang, 2026](https://arxiv.org/abs/2601.17684) (abstract and introduction) | the same | a certified, structured mismatch | a code that is not arithmetic coding and survives larger mismatches | measured | no |
| [Samoilenko, 2026](https://arxiv.org/abs/2611.09848) (read) | sender: no model, only hashes. Receiver: a language model | the hash | 857 of 1,000 short texts recovered at the first try; the rest by an answer and a resend. Dearer than a small trained compressor | measured | no |
| [Deletang and others, 2024](https://arxiv.org/abs/2309.10668) (abstract) | both have the same language model | everything | a good predictor is a good compressor | 0 | no |

## The theorems, exactly

**alpha-close.** P and Q are alpha-close if P(m) <= alpha Q(m) and
Q(m) <= alpha P(m) for *every* message m.

**Error-free code (Juba and others, 2011, Observation 1).** The two sides share
a random dictionary that is independent of P, Q and m. The sender knows P and
alpha. For every alpha-close Q and every m, the receiver decodes m with
probability 1, and the expected length, with m drawn from P, is at most
H(P) + 2 log2(alpha) + 2.
*In words:* say just enough that your meaning beats every other reading by a
factor alpha squared in your own eyes. Then it is still the best reading in
the eyes of anybody within alpha of you.

**It cannot be much better (Braverman and Juba, 2019, Theorem 6).** For every
error-free code and every large enough alpha, some alpha-close pair costs at
least 2 log(alpha) - 3 log log(alpha) - O(1) bits more than the best code for P.

**With errors (Theorem 7).** A message m gets ceil(log2(alpha / (P(m) e)))
bits. The receiver decodes it with probability at least 1 - e. The proof needs
only Q(m) >= P(m) / alpha, and it holds for each message by itself.
*In words:* you pay for how much *less* likely your message is to them than to
you. If they find it more likely than you think, you waste bits and lose
nothing.

**That is nearly tight too (Theorem 8).** For alpha > 1/e, some pair costs at
least log(alpha) + log(1/e) - (9/2) log log(alpha) - O(1).

**Lengths.** In these papers the end of the message is given for free. A code
that must also mark its own end costs a little more.

## People

| Work | What it found | What it says about the third prior |
|---|---|---|
| [Clark and Brennan, 1991](https://doi.org/10.1037/10096-006) (read) | People work together until they "mutually believe that they have understood what we meant well enough for current purposes", with the least *joint* effort | We do not guess the common ground once. We check it, as cheaply as the medium allows |
| [Frank and Goodman, 2012](https://doi.org/10.1126/science.1218633) (read) | A listener as a Bayesian who assumes an informative speaker predicted people's bets on one-word references (r = .99) | The prior is measured as "common knowledge", so one prior serves both. It is not a model of two different priors |
| [Camerer, Loewenstein and Weber, 1989](https://doi.org/10.1086/261651) | Better-informed people could not ignore what they knew when they predicted others | We take Q to be near P |
| [Newton, 1990](https://gwern.net/doc/psychology/cognitive-bias/illusion-of-depth/1990-newton.pdf) (read) | 40 people tapped 120 songs. They expected listeners to name 50%; listeners named 3 (2.5%) | The same, at its largest |
| [Kruger, Epley, Parker and Ng, 2005](https://doi.org/10.1037/0022-3514.89.6.925) (abstract) | People believe that they convey more over e-mail than they do | The same, in writing |
| [Savitsky and others, 2011](https://doi.org/10.1016/j.jesp.2010.09.005) (title and citations) | More of this egocentrism among friends than strangers | A close partner can be the riskier one |
| [Lau, Geipel, Wu and Keysar, 2022](https://doi.org/10.1037/xge0001213) (read) | With a shared language, listeners got 44% and believed 85%; speakers believed 70%. Chance was 25% | The *listener* cannot tell either |

**A number to quote with care.** The tapping study's results section and its
Table 1 say 3 of 120. Its abstract says "two out of one hundred fifty", and
another page says 3 of 150. Use 3 of 120, the number with a table behind it.

## What we did not find

- An experiment in which one language model has different *contexts* at the two
  ends and somebody measures how often the message goes wrong, and how it
  looks to the receiver. The mismatch papers above treat numerical noise. We
  searched for an evening, not systematically, so this is no claim of novelty.
- A measured alpha for real contexts, of people or of models.
- A test of whether *people* add length in proportion to the log of the
  difference that they expect. The 2011 paper suggests it and has no data.
- A model of speech with three separate priors, fitted to people. It may exist
  under a name that we did not search for.

## What we must not claim

That we discovered that compression extends to a sender and a receiver who
differ, that the price is a log ratio, or that a language model at the
receiver can decode a hash. All three are published.
