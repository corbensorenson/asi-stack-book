# Private Site migration

21 December 2026. Work order M01–M16, with M12 throughout. The editorial roadmap and public delivery settings remain unchanged.

* Baseline. Main, Pages root and latest at 9dc787ac7689b98563782e649a5ab4a42f7c58e8. The audit compares dc027be19 to that P01–P10 revision. The original owner-only Site has one version, c003040f82e3091d0eee8954cdb7a8cb8864e6e8. Preserved its Git bundle and audit package in build/asi-migration with checksums.
* M01. Registered a separate owner-only Cloudflare Site. Local diagnostic bundle refused because of three Finder files. Use the clean Actions artifact from 50792995182 with independent ZIP digest instead. Archive and diagnostic controls stay outside the publish tree.
