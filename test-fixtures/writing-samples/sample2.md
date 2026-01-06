# Why Event-Driven Architecture Changed My Mind

I used to think event-driven architecture was over-engineering. Then I built a payment processing system.

Turns out, when you're handling real money, you need every trick in the book.

## The Problem

Our monolithic payment service was a house of cards:

- Order processing blocked on payment confirmation
- Failed payments locked up entire workflows
- Retry logic was a nested mess of if-statements
- Debugging was archeology

We needed a better way.

## The Shift

Event-driven architecture flipped our thinking:

**Instead of calling services directly**, we published events. "Payment initiated." "Payment succeeded." "Payment failed."

**Instead of waiting for responses**, services subscribed to events they cared about. Order service listens for payment success. Notification service listens for everything.

**Instead of complex orchestration**, we got emergent behavior. Each service does its job when its trigger event fires.

In my experience, this is the real magic: decoupling. Services don't know about each other. They just react to events.

## What We Gained

The benefits were immediate:

- **Resilience**: A failed notification doesn't block payment processing
- **Scalability**: Add consumers without touching publishers
- **Auditability**: Event log is our source of truth
- **Flexibility**: New features subscribe to existing events

The key insight is that events model reality better than RPC calls. In the real world, things happen and other things react. That's an event-driven system.

**Now I'm a believer.**
