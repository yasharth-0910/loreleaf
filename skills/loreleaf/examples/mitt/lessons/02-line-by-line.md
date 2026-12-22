---
id: 2
title: The whole library, line by line
goal: Read every line of mitt that runs, and explain the two that look strange.
minutes: 40
terms: Map, closure, splice, slice, unsigned shift
---

The file `src/index.ts` has 123 lines. Most of them are types and comments, which vanish when it's built. The built file on npm is 349 bytes, or 227 after compression. You can hold all of it in your head, and at the end of this lesson you will.

```predict
Q: Three handlers sit on "ring": A, B and C. A removes itself while it runs. You call `emit('ring')` once. Which handlers should run? And which might be missed, if the code is careless?
A: All three should run, because all three were signed up when the call came in. A careless loop misses **B**. mitt had exactly this bug until December 2017. You'll see why in a minute.
```

## One Map, three functions

```picture The panel and its three buttons
LIKE: The switchboard is a table: on the left the names of the lines, on the right who is plugged in. The operator has three buttons, "plug in", "pull out" and "call". All three work on the same table.
BREAKS: A real panel has a fixed number of lines. Here a line appears the first time somebody asks for it.
```

The table is a `Map`, and this is where it's made:

```ts src=src/index.ts:46-52@6b41670516
export default function mitt<Events extends Record<EventType, unknown>>(
	all?: EventHandlerMap<Events>
): Emitter<Events> {
	type GenericEventHandler =
		| Handler<Events[keyof Events]>
		| WildcardHandler<Events>;
	all = all || new Map();
```

Only the last line runs. The rest is for TypeScript, and lesson 3 is about it. You may pass in a `Map` of your own. If you don't, you get a new one.

```grid What is inside all after four calls to on
#name | #first | #second
sold | thank | count
returned | refund | -
'*' | log | -
```

There's no class and no `this`. The three functions remember `all` because they were created next to it. That's a **closure**, and it's why you can pass `emitter.emit` around on its own and it still works.

## on

```ts src=src/index.ts:66-73@6b41670516
on<Key extends keyof Events>(type: Key, handler: GenericEventHandler) {
	const handlers: Array<GenericEventHandler> | undefined = all!.get(type);
	if (handlers) {
		handlers.push(handler);
	} else {
		all!.set(type, [handler] as EventHandlerList<Events[keyof Events]>);
	}
},
```

Is there already a list for this name? Then add to the end. If not, start one. The `!` after `all` only tells TypeScript "this isn't empty, trust me".

Nothing checks whether the handler is already there. Add the same function twice and it runs twice. That's on purpose: a test in the repo says so, and points to Node's emitter, which does the same.

## off, and the first strange line

```ts src=src/index.ts:82-91@6b41670516
off<Key extends keyof Events>(type: Key, handler?: GenericEventHandler) {
	const handlers: Array<GenericEventHandler> | undefined = all!.get(type);
	if (handlers) {
		if (handler) {
			handlers.splice(handlers.indexOf(handler) >>> 0, 1);
		} else {
			all!.set(type, []);
		}
	}
},
```

`splice(position, 1)` cuts one item out of the array. `indexOf` finds the position. But what if the handler isn't in the list? Then `indexOf` answers `-1`, and `splice` reads `-1` as "the last one". You'd throw out an innocent handler.

`>>> 0` repairs that without an `if`. It reads the number as a whole number without a sign, so `-1` becomes 4,294,967,295.

```worked
Q: The list is `[a, b, c]`. Someone calls `off('ring', x)`, but `x` was never added. What happens with `>>> 0`?
STEPS: 1. `indexOf(x)` is `-1`
2. `-1 >>> 0` is 4294967295
3. `splice(4294967295, 1)` starts far behind the end, so there's nothing to cut
4. The list stays `[a, b, c]`
YOURS: Same call, but without `>>> 0`. What's left in the list?
A: `[a, b]`. `splice(-1, 1)` counts from the end, so it removes `c`, which nobody asked for.
```

```compare Two ways to write the same thing
With an if | With >>> 0
Code | `if (i !== -1) handlers.splice(i, 1)` | `handlers.splice(i >>> 0, 1)`
Easy to read? | Yes | Only if you know the trick
Size | A few bytes more | Smaller
Choose it when | Nearly always | Every byte is counted, as here
```

Leave the handler out completely, and `off('ring')` replaces the whole list with an empty one.

## emit, and the second strange line

```ts src=src/index.ts:103-121@6b41670516
emit<Key extends keyof Events>(type: Key, evt?: Events[Key]) {
	let handlers = all!.get(type);
	if (handlers) {
		(handlers as EventHandlerList<Events[keyof Events]>)
			.slice()
			.map((handler) => {
				handler(evt!);
			});
	}

	handlers = all!.get('*');
	if (handlers) {
		(handlers as WildCardEventHandlerList<Events>)
			.slice()
			.map((handler) => {
				handler(type, evt!);
			});
	}
}
```

First the handlers of that name, then the ones on `'*'`, which also get the name. The strange part is `.slice()`: a copy of the list, made only to loop over it. Step through what happens without it.

```trace emit without the copy: A removes itself
for (let i = 0; i < list.length; i++) {
  const handler = list[i]
  handler()
}
# The call comes in
@ 1
Three handlers are waiting.
list = A, B, C
i = 0
# A runs, and removes itself
@ 2, 3
`off` cuts A out of the very array the loop is walking on. Everything moves one place to the left.
list = B, C
i = 0
ran = A
# The loop moves on
@ 1
Next is position 1. But B has just moved to position 0.
list = B, C
i = 1
ran = A
# C runs
@ 2, 3
B was skipped. No error, no warning.
list = B, C
i = 1
ran = A, C
```

With `.slice()`, the loop walks on a copy that nobody can change. All three run, and A is still gone the next time.

```warn Easy to get wrong
Changing a list while you loop over it goes wrong in almost every language. Some skip items, some crash, some loop forever. The two usual ways out: loop over a copy, or collect what you want to remove and do it afterwards.
```

```try
DO: Write a tiny emitter without the copy and see B disappear. Guess both lines before you run it.
RUN: node -e "
function run(copy) {
  const list = [], ran = []
  const A = () => { ran.push('A'); list.splice(list.indexOf(A), 1) }
  list.push(A, () => ran.push('B'), () => ran.push('C'))
  ;(copy ? list.slice() : list).map((h) => h())
  return ran.join(' ')
}
console.log('no copy:', run(false))
console.log('copy:   ', run(true))
"
EXPECT: `no copy: A C`, then `copy:    A B C`.
WHY: The only difference is `.slice()`. That's the whole fix from 2017.
```

```deeper Why .map() and not .forEach()?
`map` builds a new array of results, which nobody uses here, so `forEach` would say more clearly what's meant. The likely reason is size: `map` is four letters shorter. In normal code, write `forEach` or `for...of`. A library that counts bytes plays by other rules than your app.
```

## Check yourself

```quiz
Q: What does `>>> 0` protect against in `off`?
- [ ] Removing a handler while `emit` is still running
- [x] Removing the last handler when the given one isn't there
- [ ] Removing only one copy when a handler was added twice
- [ ] Removing from an event name that was never used
WHY: "Not found" is -1, and splice reads -1 as the last item. An unknown event name is caught earlier, by `if (handlers)`.
```

```quiz
Q: The same function was added twice with `on`. You call `off` with it once. How often does it run on the next `emit`?
- [ ] Not at all, `off` removes every copy of it
- [x] Once, `off` removes only the first copy
- [ ] Twice, `off` ignores handlers added twice
- [ ] It throws, because the list is no longer valid
WHY: `indexOf` finds the first match and `splice(i, 1)` cuts out exactly one.
```

```quiz
Q: During `emit`, handler A adds a new handler D to the same event. Does D run in this same `emit`?
- [ ] Yes, it's at the end of the list, so the loop reaches it
- [ ] Yes, but only when there was no other handler left
- [x] No, the loop walks on a copy made before D was added
- [ ] No, `on` waits until every running `emit` has finished
WHY: The copy freezes who gets called. D is in the real list and runs from the next call on.
```

```open
Q: Suppose mitt used a `Set` instead of an array. Would the skipping bug have happened? What else would change?
A: It wouldn't have skipped B: a Set may lose items during a loop without missing the others. But adding the same handler twice would then only count once, and that's different from what mitt promises.
```

```open
Q: A handler throws an error. What happens to the handlers after it, and to the code that called `emit`?
A: The handlers after it never run, and the error comes out of `emit`, into the code that called it. mitt has no try/catch. Lesson 4 looks at whether that's a flaw or a choice.
```

```card
Q: What data structure holds the handlers in mitt?
A: A Map from the event's name to an array of handlers.
```

```card
Q: Why does `emit` call `.slice()`?
A: To loop over a copy, so that handlers can be added or removed while it runs.
```

```card
Q: What is `-1 >>> 0`?
A: 4294967295. It turns "not found" into a position that doesn't exist.
```

```say
mitt keeps one table, from event names to lists of functions. `on` adds to a list, `off` cuts one out, `emit` calls them in order. Two lines look odd. In `off`, a bit shift turns "not found" into a huge number, so that it doesn't remove the wrong handler. In `emit`, it loops over a copy of the list, because a handler may remove itself while the loop is running. Before that copy was added, the next handler got skipped.
```

```recap
- One Map, three functions around it, no class.
- `on` never checks for duplicates. Added twice means called twice.
- `>>> 0` makes "not found" harmless in `off`.
- `.slice()` lets handlers come and go during `emit`.
- Never change a list while you're looping over it. Loop over a copy.
```
