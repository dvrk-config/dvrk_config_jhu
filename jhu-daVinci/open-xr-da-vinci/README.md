# JHU da Vinci with physical and OpenXR consoles

One system runs the real SUJ, ECM, PSM1, and PSM2. Both consoles pair the
right hand with PSM1 and the left hand with PSM2, and each has a two-handed
ECM teleop.

- `console` uses the physical MTMs, pedals, ISI head sensor, and stereodisplay.
  It retains the endoscope focus controller wiring.
- `console_openxr` uses the Quest controllers through `sawOpenXR`. Its two
  virtual masters are named `MTMLXR` and `MTMRXR` in dVRK.

## Run

With the workspace built and sourced, launch the robot and both video branches:

```bash
ros2 launch dvrk_config_jhu openxr_davinci_dual_console.launch.py
```

To bring up video on its own, pass `robot:=false`. Use the physical viewer's
Display Outputs controls to place the left and right windows on the
corresponding stereodisplay monitors. The launch owns both DeckLink inputs,
so stop any existing da Vinci or OpenXR capture launch before starting it.

The physical console's PSM1, PSM2, and ECM teleops are selected at startup.
To hand over control, disable teleop on the outgoing console in the dVRK
system GUI, select the two PSM teleops and the ECM teleop on the incoming
console, then enable teleop there. dVRK unselects the conflicting pairings
when the incoming pairings are selected.

## GStreamer

The shared `../stereo_source.json` captures SDI devices 0 and 1 into
`@dvrk:stereo_source:stereo`. Two clients read that left/right
side-by-side stream:

| Console | Alignment config and output | Display config and destination |
| --- | --- | --- |
| da Vinci | `stereo_alignment.json` → `@dvrk:stereo_alignment:stereo` | `stereo_display.json` → separate eye windows, with overlays from `/console` |
| OpenXR | `stereo_alignment_openxr.json` → `@dvrk:stereo_alignment:openxr` | `stereo_display_openxr.json` → `@dvrk:stereo_display:openxr-overlay`, with overlays from `/console_openxr` |

`../open-xr/sawOpenXR-dvrk-socket.json` connects the headset to the OpenXR
overlay socket through `videoscale ! videoconvert`. The branches use
`stereo_color_adjustment.json` and `stereo_color_adjustment_openxr.json`
for their respective color calibrations. To use the Slicer picture-in-picture
feed, add the `pip_gst_inputs` block from `../stereo_display.json` and start
its producer before launching.
