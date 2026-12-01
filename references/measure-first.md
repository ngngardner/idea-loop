# The measure comes first

A number is fit to climb on when it has passed tests of its own. Run these before the first
round and write the results into the first write-up, under "The measure".

## The tests

1. **Known order.** Find two or three things whose order you already know: the system as it
   is and a deliberately broken version; a strong reference and a weak one; something a
   person has already judged. The number must put them in that order, clearly. When it
   cannot, the number is measuring something else: fix it before climbing. When nothing's
   order is known, make a case: break the system on purpose (remove a part, shuffle an
   input) and check that the number falls.
2. **A thing against itself.** Split one source in two, or run the same configuration
   twice. The number must read "no difference". When it does not, the measure is keying on
   something that is not the system (an id, an order, a file).
3. **The noise floor.** Run one configuration several times, changing only what changes by
   chance (the seed, the sample). The spread is the floor. Record it per number, guards
   included. A change smaller than the floor is not a change.
4. **Like with like.** Decide how a run is made (batch size, cache state, sample, seed) and
   compare only runs made that way. A number from another way of running is another number.

## What to set aside

- **A held-out set** the climb never reads. It is looked at once, at the end of a round. A
  gain on the practice set that is not there on the held-out set was overfitting.
- **More than one practice set** when they exist, so a gain is not one set's quirk.
- **A slower check** for the end of a round: a judge model, or a person reading pairs
  blind. Where it disagrees with the fast number, the fast number is fixed before the next
  round. A change of judge is a change of measure: compare under one judge and say which.

## The keep rule

Write it down before the first experiment:

> Keep a change when the primary number improves by more than its noise floor and no guard
> worsens by more than its own floor.

Guards are the things that must not be traded away: correctness, speed, cost, a failure
rate. Name them with the primary.

## Measurement problems found

Every first write-up carries this section, even when it is short: what was wrong with the
measure when it was first run (inflated gold, a cache keyed on the wrong thing, a judge with
a bias) and what was done. A measure that had no problems was not looked at hard enough.
