## event
MEANS: A name for something that happened, such as "saved" or "ring".
HERE: Any string or symbol. mitt doesn't have a fixed list.
ALSO: events
LESSON: 1

## handler
MEANS: A function you hand over so that it gets called later, when an event happens.
HERE: Stored in a plain array, in the order they were added.
ALSO: handlers, listener, listeners
LESSON: 1

## emit
MEANS: To announce that an event happened, so every handler for it runs.
HERE: `emit(type, event)`. It runs the handlers right away, one after the other.
ALSO: emits
LESSON: 1

## event emitter
MEANS: The object in the middle that remembers who is listening and passes each announcement on.
HERE: What `mitt()` returns: `all`, `on`, `off` and `emit`.
ALSO: emitter
LESSON: 1

## coupling
MEANS: How much one piece of code has to know about another. Less is easier to change.
ALSO: coupled
LESSON: 1

## wildcard
MEANS: A handler that hears every event, whatever its name.
HERE: Registered under `'*'`. It gets the event's name first, then the data.
LESSON: 1

## Map
MEANS: JavaScript's built-in table from keys to values.
HERE: `all` is a Map from an event's name to its array of handlers.
LESSON: 2

## closure
MEANS: A function that keeps using a variable from the place where it was created.
HERE: `on`, `off` and `emit` all share the same `all`, with no class and no `this`.
LESSON: 2

## splice
MEANS: An array method that removes items in place, so the array itself changes.
HERE: How `off` removes a handler.
LESSON: 2

## slice
MEANS: An array method that returns a copy and leaves the original alone.
HERE: `emit` loops over a copy, so handlers may come and go during the loop.
LESSON: 2

## unsigned shift
MEANS: `>>>`, an operator that treats a number as a 32-bit whole number without a sign. `-1 >>> 0` is 4294967295.
HERE: One of the two strange-looking lines in mitt. It makes "not found" harmless.
ALSO: >>>
LESSON: 2
