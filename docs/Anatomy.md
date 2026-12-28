# Hands, arms and prop contact

Use the anatomy field in the review page or the anatomy object in a CLI record. Set limbs to none, arms or hands. For hands also document the driving arm even when cropped. Use one arm entry per visible anatomical side. The editor binds measurements to the current proof hash when saved. Leave proof hashes out of new records. Never reuse coordinates from a previous drawing without checking them against the changed art.

**Practical shortcut** — Ask an agent to mark these structures using this guide and studio.py. A complete visible hand needs real measurements. Use the cropped-limb template only when the missing landmarks truly prevent trustworthy measurements.

### Follow the action

1. Trace shoulder, elbow, cuff, wrist, palm, knuckles and digits in order. Identify the person's own left or right. Confirm palm or back of hand, thumb side, nails, finger overlap and depth. A mirrored hand or an impossible shoulder path warrants correction even if ratios pass.
2. For a visible elbow, find the inner crease and the turn of the outer contour. Look for cloth compression at a bend. Check both proof and small sizes. Verify whether the gesture and prop make sense without their names.
3. Choose a reference with a similar view and degree of flexion. Use this character's first approved thumb projection as the thumb peer. Do not treat a bent or hidden finger as a complete extension.

For a wave, orient the hand before checking the thumb. With upright fingers and the palm facing you, the person's right thumb appears on your right and the left thumb on your left. The back of the hand reverses this rule. Rotate the view mentally for a tilted hand. Trace the arm even when the hand crosses the torso.

### Example of an exclusion

Use only for a hand disappearing behind an object. Replace the observations with what is visible. For two arms include both sides.

```json
{
  "hand_exclusion":"Only right fingertips emerge above the mug. Palm and finger bases are hidden.",
  "arms":[{"side":"right","basis":"Fingertips overlap the far rim.","exclusion":"No visible wrist or elbow.","bend_expected":false}]
}
```

### Measurements

Coordinates below demonstrate format only. Replace all values. A visible stack of four curled fingers uses five ordered boundaries from index to little. Span endpoints must match the first and last stack points. For an extended digit, measure the exposed base to tip and mark widths at 35%, 50% and 65% along that axis, perpendicular to it. Use stack, digits or both as appropriate. Include wrist width when visible.

```json
{
  "hands":[{
    "side":"right","pose":"thumb-up","basis":"First clear upright thumb in this pack",
    "span":[[30,60],[30,80]],
    "stack":[[30,60],[30,65],[30,70],[30,75],[30,80]],
    "digits":{"thumb":{"extension":[[20,60],[20,40]],"sections":[[[16,53],[24,53]],[[16,50],[24,50]],[[16,47],[24,47]]]}}
  }],
  "arms":[{
    "side":"right","basis":"Wrist aligns with the cuff in the foreground.",
    "shoulder":[65,60],"elbow":[28,113],"wrist":[25,85],"edge1":[15,100],"edge2":[38,98],
    "bend_expected":true,"crease":true,"contour":true,"depth":true,"overlap":"Fist projects in front of the sleeve.","small_read":true
  }]
}
```

For an existing reference add `"peer":"thumbs-up"` and optionally `"peer_index":0` to the hand entry. The first peer hand is index zero. Use an approved reaction with the same pose code and comparable digits. The utility binds its hash on save. Recheck if that winner changes. The median digit width, aspect, taper, palm and wrist ratios, and visible finger shares can trigger inspection. Finger band ratios above 1.70 can reflect a curled or receding finger.

For arms, edge1 and edge2 span the middle forearm. Record evidence for depth shortening. A missing bend cue or a projected elbow angle above 155 degrees for a bent pose calls for review. Comparable upper and forearm projections outside a ratio of 0.65–1.50 need a second look. Optional raised_pump marks a high fist. Its special reach and width rules are provisional. Use actual matched poses before making changes.

### Props and working surfaces

Trace the physical action, grip, working plane and occlusion order. For a visible pen against a page, supply contact as below. Order the surface corners clockwise in screen coordinates. The tip must be inside the broad face and meet the stroke. The checker flags a gap over one pixel, clearance below eight pixels or a failed small read. If the tip is truly behind a tablet, omit contact and explain the visible evidence in notes. Do not invent a hidden point. Check rims, clips, handles and sleeves by eye.

```json
{"contact":{"face_visible":true,"surface":[[20,65],[90,65],[90,120],[20,120]],"tip":[50,80],"stroke":[50,80],"observation":"Tip meets the drawn line on the facing sheet.","small_read":true}}
```
