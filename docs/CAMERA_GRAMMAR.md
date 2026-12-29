# Camera grammar

The basic pattern of a one-take video is **hold, fast move, hold**. A move is not there to be admired; it carries the viewer to the next place. Holds get most of the time.

## 1. Think of the camera as an orbit

Instead of keyframing positions, answer four questions: what am I looking at (`target`), from how far (`dist`), from which side (`yaw`), and from how high (`pitch`)? The subject then stays in frame however fast the camera moves.

## 2. A hold is never dead

Even in a hold of 1 to 2.5 seconds, the camera creeps in 5-10% or turns a few degrees. If it stops completely, the next fast move feels like a jolt.

## 3. The speed curve is the feeling

| Curve | Feels like | Use it for |
|---|---|---|
| `dive` | speed builds late, soft landing | falling into a place |
| `whip` | calm, burst, calm | jumping to a new angle |
| `slam` | keeps accelerating, never settles | pushing into a surface |
| `snap` | bursts out, long settle | coming out of a surface |
| `smooth` | gentle at both ends | cranes and orbits |
| `glide` | same, with a lower top speed | long, calm dolly moves |

A `slam` followed by a `snap` makes two separate scenes feel like one move, because the speed is high on both sides of the cut.

## 4. Multiply distance, don't add it

If you interpolate from 88 to 7 in a straight line, the subject suddenly explodes in size at the end. The kit interpolates `log(dist)`, so the zoom feels even all the way.

## 5. Three ways to hide a scene change

- **Surface:** push into cloth or a wall until it fills the frame, change the scene, pull out of the same texture.
- **Wipe:** something passes right in front of the lens: a pillar, a vehicle, a page.
- **Blur:** the fastest part of a whip.

The change itself takes one or two frames. In the demo, a test checks that the sail covers the lens at that moment.

## 6. Follow with a small delay

Let the camera's yaw turn 0.3-0.4 seconds after the subject does. Without that delay the camera looks glued to it.

## 7. Widen the lens during fast moves

Open the field of view by 10-14 degrees in the middle of a move and bring it back (`fov_kick`), together with motion blur.

## 8. Keep changing the axis

Avoid two moves in a row in the same direction. Go forward, up, straight down, sideways, then forward again. A plan view (`pitch` above 85) is the cleanest reset between two eye-level shots.

## 9. Close the loop

End on the pose you started from. Roll and yaw may finish on 360; the picture is the same.
