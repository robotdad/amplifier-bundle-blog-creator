# The Cache Invalidation Problem Nobody Talks About

"There are only two hard things in Computer Science: cache invalidation and naming things." - Phil Karlton

I used to laugh at that quote. Then I spent three months debugging stale data in production.

## The Setup

We had a classic caching layer:

- Redis in front of PostgreSQL
- 5-minute TTL on everything
- Seemed reasonable

What could go wrong?

## Everything Goes Wrong

Turns out, a lot:

**Update storms**: User updates their profile. Cache expires. Ten concurrent requests all hit the database. Database melts.

**Thundering herd**: Cache warms up at midnight. Every entry expires at 12:05am. Database has a bad time.

**Partial updates**: Update user's email in the database. Cache still has old email. User gets confused. Support tickets pile up.

In my experience, cache invalidation is hard because you're fighting physics: data in two places wants to diverge.

## What Actually Works

After many late nights, here's what saved us:

**Cache-aside pattern with versions**: Don't just cache data. Cache data + version number. Check version before serving.

**Probabilistic expiration**: Instead of TTL=300, use TTL=random(270,330). Spreads expiration over time.

**Write-through for critical paths**: User updates email? Update cache immediately. Don't wait for expiration.

**Tag-based invalidation**: Group related cache entries. Invalidate the group, not individual keys.

The key insight is this: perfect cache consistency is impossible. Pick your consistency model, then build for it.

We went with eventual consistency + version checks. Good enough for 99% of cases. The 1% gets fresh data from the database.

**Problem solved? Good enough solved.**
