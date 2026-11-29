# Exact receiver observations by package

**RO1.** For xmlchars 2.2.0 with the primary withheld, give the caller and gateway response byte totals, show the header and body amounts that explain their difference, and identify which service read actually supplied the verified fallback.

**RO2.** In the live observed socks-proxy-agent 8.0.4 pair, a reviewer calculates the gateway's added response bytes by taking its forwarded body plus gateway headers. Check that calculation against the retained pair and explain the upstream-header difference. State whether either arm used a secondary read.

**RO3.** For optionator 0.9.4 under the wrong-body control, distinguish the origins and request counts of the two nominal upstream reads from the gateway-to-caller response. What did each placement decide, and what bytes were charged on the decision path?

**RO4.** For remark 14.0.3, compare elapsed caller time and disposition across the observed and primary-withheld pairs. In which pair was the gateway faster? Explain why the result does not support treating placement as a constant speed effect across conditions.
