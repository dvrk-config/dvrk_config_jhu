# Two Haply masters with the JHU da Vinci Si patient cart

From a built, sourced workspace, with Haply Service running:

```bash
ros2 launch dvrk_config_jhu haply_davinci_si.launch.py
```

The launch starts `dvrk_robot::dvrk_system`, SDI capture/alignment/display, and
`dvrk_console::control_panel`. Homing and teleoperation remain operator actions.
To run the system and panel without opening the cameras, add `video:=false`.
To leave the control panel to another session, add `control_panel:=false`.

The Goovis HMD displays side-by-side stereo video and supplies operator presence
through its USB HID head sensor (`hid/goovis-hd.json`). The default system file
uses `PEDALS_GOOVIS_HEAD_SENSOR`. Original foot pedals remain on the
Classic MTML QLA controller (`IO1`, board 0), accessed over the existing JHU
`udpfw` port. Keep that controller connected even though both physical MTM arm
components have been replaced. The Si patient controllers do not provide these
pedal inputs. An alternate system file supports the original ISI head sensor:

```bash
ros2 launch dvrk_config_jhu haply_davinci_si.launch.py head_sensor:=isi
```

Both system files keep the existing Si patient-cart serials and SUJ frames:
ECM `438610`, PSM1 `334809`, PSM2 `586288`, and PSM3 `698534`.
MTMR selects PSM1 or PSM3; MTML controls PSM2. The camera pedal selects ECM
teleoperation with both masters. Teleoperation uses haptic generic masters,
disables automatic MTM alignment, and starts with PSM scale `0.2`.

`sawHaplyService-JHU-MTML-MTMR.json` selects the existing JHU pair at
`ws://localhost:10001`: MTMR base `0699`, stylus `1605`; MTML base `069E`,
stylus `1606`. The generic-arm HRSV transforms come from the existing two-Haply
Isaac profile; the Haply service file does not apply a second base transform.
These placements must match the devices' physical placement during testing.

Video settings copy the neighboring `sdi` profile's DeckLink devices 0 and 1
and alignment values. The display opens one side-by-side window for the Goovis
HMD, retains the Si profile's -150 px horizontal offset, and publishes
`@dvrk:stereo_display:haply-overlay` for the control panel. The panel can also
select the raw eye and aligned-stereo sockets.

Files are ready to launch with the above JHU device assignments. Hardware
operation, sensor polarity, and master-frame alignment have not been tested by
the configuration changes themselves. Follow the normal real-robot startup
procedure when testing this profile.
