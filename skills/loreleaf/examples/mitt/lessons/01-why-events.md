---
id: 1
title: Why events exist
goal: Explain what on, emit and off do, and when you'd want them instead of a normal function call.
minutes: 25
terms: event, handler, emit, event emitter, coupling, wildcard
---

You have a shop. When somebody buys something, you have to send an email, lower the stock and update a chart. So `buy()` calls three functions. Next month there's a loyalty card, and `buy()` calls four. Then five. A function about buying now knows about emails, charts and cards.

```predict
Q: You want `buy()` to stay the same, however many things have to happen after a purchase. How could you do that?
A: Turn it around. `buy()` only announces "sold". Whoever cares about a sale signs up for that announcement. A new feature signs up by itself, and `buy()` never changes again.
```

## The switchboard

```picture An old telephone switchboard
LIKE: In the middle sits an operator with a big panel. Every line on the panel has a name. If you want to hear about "sold", you ask for a cable to be plugged into that line. When somebody calls in on "sold", the operator rings everybody plugged in there. The caller doesn't know who they are, or how many.
BREAKS: A real call is a conversation. Here nobody can answer. The caller announces something and gets nothing back.
```

The operator is the **event emitter**. The named line is an **event**. Each cable is a **handler**: a function that waits to be called.

```compare Calling directly, or announcing
Direct call | Event
Who knows whom | The caller knows every function by name | The caller knows only the event's name
Adding something new | Change the caller | Add one line somewhere else
Getting an answer | Yes, a return value | No
Following it in the code | Easy, jump to the function | Harder, search for the event's name
```

The last row matters. Events make parts independent, which is called loose **coupling**. The price is that you can't see at a glance what happens next.

## mitt in four calls

mitt is an event emitter in one small file. This is all of its everyday use:

```js example
import mitt from 'mitt'

const shop = mitt()
const thank = (order) => console.log('Email to', order.name)

shop.on('sold', thank)                      // plug in
shop.emit('sold', { name: 'Asha' })         // call: Email to Asha
shop.off('sold', thank)                     // pull the cable
shop.emit('sold', { name: 'Ben' })          // nobody is listening. No error
```

```flow What happens on emit
emit('sold', order) | Someone announces it
Look up "sold" | Which handlers are on that line?
Call each one | In the order they signed up
Call the '*' ones | They hear every event
```

```trace Watch the panel change
shop.on('sold', thank)
shop.on('sold', count)
shop.emit('sold', order)
shop.off('sold', thank)
shop.emit('sold', order)
# Plug in the first
@ 1
mitt has never heard of "sold", so it makes a new line for it.
sold = thank
# Plug in the second
@ 2
The line exists. The new handler goes at the end.
sold = thank, count
# Call
@ 3
Both run, one after the other, in that order.
sold = thank, count
calls = thank, count
# Pull one cable
@ 4
Only that one is removed.
sold = count
# Call again
@ 5
sold = count
calls = count
```

## The line that hears everything

A handler on `'*'` is a **wildcard**. It gets the event's name first and the data second. It's handy for logging: one line shows you every event in the app.

```grid Who gets called? Rows are events, columns are handlers
- | #thank, on "sold" | #refund, on "returned" | #log, on "*"
#emit "sold" | *yes | no | *yes, last
#emit "returned" | no | *yes | *yes, last
#emit "opened" | no | no | *yes
```

```worked
Q: `a` and `b` are both on "ring", in that order. `w` is on `'*'`. What runs on `emit('ring')`, and in which order?
STEPS: 1. Handlers of that exact name come first, in the order they signed up: `a`, then `b`
2. Then the wildcard handlers: `w`
3. So: a, b, w
YOURS: Now `w` was added **first**, before `a` and `b`. What's the order for `emit('ring')`?
A: Still a, b, w. mitt always finishes the handlers of that name before it looks at `'*'`. The order in which you sign up only counts within one line.
```

```warn Easy to get wrong
Many people think events are asynchronous, like a message that arrives later. In mitt they aren't. `emit` calls every handler right there and only returns when the last one has finished. A slow handler makes `emit` slow.
```

```try
DO: Guess the four lines first. Then run it in an empty folder, with Node installed.
RUN: npm init -y && npm install mitt
cat > try.mjs <<'EOF'
import mitt from 'mitt'
const bell = mitt()
bell.on('*', (type) => console.log('heard', type))
bell.on('ring', () => console.log('handler'))
console.log('before')
bell.emit('ring')
console.log('after')
EOF
node try.mjs
EXPECT: `before`, `handler`, `heard ring`, `after`.
WHY: "after" comes last, because `emit` waits for both. And the wildcard ran second although it signed up first.
```

```deeper When not to use events
If there's exactly one thing to do and you need its result, call the function. Events are worth it when the number of listeners changes, when the two sides shouldn't know each other, or when a library wants to tell the outside world something. A program where everything is an event is as hard to follow as one where everything calls everything.
```

## Check yourself

```quiz
Q: What does the code that calls `emit` know about the handlers?
- [ ] Their names, so it can call them in the right order
- [ ] How many there are, but not what they do
- [x] Nothing, not even whether there are any
- [ ] What each of them returned after it ran
WHY: That's the whole point. `emit` returns nothing, and with no handlers it simply does nothing.
```

```quiz
Q: `emit('sold')` has three handlers, and the second takes two seconds. When does the line after `emit` run?
- [ ] At once, the handlers run in the background
- [ ] After the first handler, the rest is put off
- [x] After all three, so more than two seconds later
- [ ] Never, a slow handler stops the program
WHY: mitt just loops and calls. Nothing is scheduled for later.
```

```open
Q: Give an example from a program you know where an event would be better than a direct call. Why?
A: Any case with one thing that happens and several parts that care: a file was saved, a user logged in, a download finished. The giveaway is that you'd otherwise keep adding calls to the same function.
```

```open
Q: A colleague says "events make code harder to read". Are they right?
A: Partly. You can't jump from `emit` to what happens next, you have to search for the event's name. That's the price of independent parts. It's worth paying when the listeners change often, and not worth it for one fixed step.
```

```card
Q: What are the three things you do with an emitter?
A: Sign up with `on`, announce with `emit`, leave with `off`.
```

```card
Q: In which order do handlers run in mitt?
A: Those of that name in the order they signed up, then the `'*'` handlers.
```

```card
Q: Is `emit` in mitt synchronous?
A: Yes. It returns after the last handler has finished.
```

```say
An event emitter sits between the code that does something and the code that reacts to it. One side announces "this happened", the other side signs up for announcements it cares about. Neither knows the other. That makes it easy to add new reactions without touching old code. The price is that you can't see from the announcement what will happen next. In mitt it's all synchronous: announcing means calling every handler right now, in order.
```

```recap
- One side announces, the other signs up. Neither knows the other.
- `on` plugs in, `emit` calls, `off` pulls the cable.
- Handlers of that name run first, in order. `'*'` handlers run last.
- It's synchronous. A slow handler makes `emit` slow.
- Use a normal call when there's one thing to do and you need its answer.
```
