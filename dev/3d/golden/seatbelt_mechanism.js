function createMechanism({ THREE, HUES, D2R, mod, clamp01, smooth }) {
  // ---------- 1. Physical dimensions (scene units, shaft along world Z) ----------
  const SPOOL_R = 0.85;       // wound webbing drum radius
  const FLANGE_R = 1.15;      // spool flange radius
  const SPOOL_LEN = 1.35;     // axial drum width
  const RATCHET_R = 1.26;     // toothed ratchet outer radius
  const RATCHET_TH = 0.16;    // tooth depth (root radius = 1.10)
  const RATCHET_Z = 0.92;     // axial plane of ratchet + locking pawl
  const CLUTCH_Z = 1.16;      // axial plane of centrifugal clutch flyweights
  const SPRING_Z = -0.98;     // axial plane of flat retraction torsion spiral
  const PAWL_PIVOT = [1.56, -0.78, RATCHET_Z]; // stationary chassis pivot outside ratchet
  const PEND_Y = -2.02;       // inertial ball cup center Y
  const STRAP_H = 2.75;       // vertical webbing run above drum

  // Closed-form pull kinematics over one 360° cycle:
  //   0..150° : Free Pull (smooth payout, sensors stay clear)
  // 150..235° : Trigger   (sudden jerk flings clutch OR vehicle tilt rolls ball)
  // 235..360° : Locked    (pawl seats in ratchet tooth; spool freezes; tension spikes)
  const isLockMode = (s) => (s.mech.mode || 'jerk') !== 'normal';

  function spoolAngleDeg(phi, s) {
    if (!isLockMode(s)) {
      // Normal mode: smooth payout (0..180) then torsion spring rewinds (180..360)
      return phi <= 180 ? 150 * smooth(0, 180, phi) : 150 * (1 - smooth(180, 360, phi));
    }
    const mode = s.mech.mode || 'jerk';
    if (phi < 150) return 85 * (phi / 150);
    if (phi < 235) {
      const u = (phi - 150) / 85;
      // Sudden jerk accelerates spool rapidly before arrest; tilt arrests gently
      const accel = mode === 'jerk' ? 85 + 95 * (u * u) : 85 + 25 * smooth(0, 1, u);
      return accel;
    }
    // Locked: spool holds dead still against the pawl tooth
    return mode === 'jerk' ? 180 : 110;
  }

  function tensionN(phi, s) {
    const gain = 0.55 + 0.9 * (s.input ?? 0.45);
    if (!isLockMode(s)) {
      return (8 + 14 * Math.sin((phi / 360) * Math.PI)) * gain;
    }
    if (phi < 150) return (10 + 8 * (phi / 150)) * gain;
    if (phi < 235) return (18 + 85 * smooth(150, 235, phi)) * gain;
    // Sharp lock load plateau then gradual unload near cycle wrap
    return (103 + 290 * smooth(235, 252, phi) * (1 - 0.12 * smooth(320, 360, phi))) * gain;
  }

  return {
    id: 'seatbelt-retractor',
    meta: {
      pageTitle: 'How a Seatbelt Retractor Locks',
      fig: 'Fig. 01',
      caption: 'Emergency locking retractor · dual centrifugal & inertial sensors',
      title: 'How a <em>seatbelt</em> locks on impact',
      lede: 'Two independent mechanical sensors watch the strap speed and the car angle. Either one trips the locking pawl into the steel ratchet within milliseconds.',
      titleBlock: { title: 'Seatbelt Retractor', dwg: 'ELR-01-2026', scale: '1:1' },
      layout: 'figure',
    },
    cycle: 360,
    start: 28,
    phases: [
      {
        name: 'Free Pull', nick: 'glide', list: 'Pull', short: 'PULL', key: 'Smooth payout', color: HUES.blue,
        text: 'Pulling slowly turns the spool against a gentle clockwork spring. The centrifugal arms stay tucked in and the weighted ball rests at the bottom of its cup.',
      },
      {
        name: 'Sensor Trigger', nick: 'trip', list: 'Trip', short: 'TRIP', key: 'Sensor trips', color: HUES.ochre,
        text: 'A sudden yank spins the spool fast enough to fling the spring-loaded clutch arms outward, or hard braking rolls the weighted ball up its cup to lift the sensor lever.',
      },
      {
        name: 'Ratchet Lock', nick: 'lock', list: 'Lock', short: 'LOCK', key: 'Teeth locked', color: HUES.red,
        text: 'The triggered cam swings the steel locking pawl straight into the ratchet gear teeth. The spool stops dead and transfers crash force straight into the vehicle frame.',
      },
    ],
    bounds: (s) => (isLockMode(s) ? [0, 150, 235] : [0, 180, 360]),
    instances: { count: 1, label: 'Retractor', short: 'ELR', offset: [0] },
    driver: {
      inputLabel: 'Pull force',
      inputHint: 'Simulates strap yank speed and crash load on the ratchet.',
      input: 0.55,
      target: (x) => 10 + 46 * x,
      inputFormat: (x) => `${Math.round(20 + 180 * x)} N`,
      inertia: 2.2,
      degPerSec: (rpm) => (rpm / 60) * 360,
    },
    speeds: [8, 4, 1],
    speed: 4,
    gauge: {
      max: 600, red: 350, minor: 25, major: 100,
      label: 'LOAD · N', unit: 'N',
      value: (s) => tensionN(s.phi[0], s),
      readout: (v) => Math.round(v),
    },
    plot: {
      label: 'Strap load vs payout angle',
      x: (phi, s) => clamp01(spoolAngleDeg(phi, s) / 185),
      y: (phi, s) => tensionN(phi, s),
      yUnit: 'N',
      xTicks: ['wound', 'payout', 'locked'],
      yMin: 120,
    },
    chart: {
      label: 'Locking cycle chart',
      note: 'Drag to scrub through free pull, sensor trigger, and pawl engagement.',
      markers: [{ at: (s) => (isLockMode(s) ? 235 : -1), kind: 'spark' }],
    },
    layers: [
      { key: 'housing', label: 'Housing', on: true },
      { key: 'spring', label: 'Spring', on: true },
    ],
    actions: [
      {
        label: 'Sudden Jerk',
        active: (s) => (s.mech.mode || 'jerk') === 'jerk',
        run(s) { s.mech.mode = 'jerk'; },
      },
      {
        label: 'Vehicle Tilt',
        active: (s) => s.mech.mode === 'tilt',
        run(s) { s.mech.mode = 'tilt'; },
      },
      {
        label: 'Normal Pull',
        active: (s) => s.mech.mode === 'normal',
        run(s) { s.mech.mode = 'normal'; },
      },
    ],
    view: {
      target: [0.15, 0.2, 0.15],
      dir: [2.2, 1.35, 5.2],
      radius: 3.1,
      radiusFigure: 3.25,
      radiusCompact: 3.8,
      minDist: 4.5,
      maxDist: 30,
      box: [[-1.9, -2.6, -1.4], [2.1, 3.3, 1.7]],
    },
    compactCallouts: [1, 3, 4, 6, 7],

    build(kit, { state }) {
      const {
        part, ghost, explodable, toon, M, zCyl, yCyl, roundedBox,
        ratchetGeometry, pawlGeometry, spiralSpringGeometry, markLine,
        inkRingZ, flash, lineMat, scene,
      } = kit;

      state.mech.mode = 'jerk';
      const root = new THREE.Group();
      scene.add(root);

      // Cloned materials for parts that tint red under lock/load
      const pawlMat = toon('#d39a63');
      const clutchArmMat = toon('#d8b467');
      const ballMat = toon('#d8b467');
      const basePawlCol = new THREE.Color('#d39a63');
      const baseGoldCol = new THREE.Color('#d8b467');
      const redCol = new THREE.Color(HUES.red);
      const ochreCol = new THREE.Color(HUES.ochre);

      // ---------- 1. Stationary Mounting Frame & Guide Slot ----------
      const frameGrp = new THREE.Group();
      root.add(frameGrp);

      // U-shaped stamped steel chassis bracket
      const backPlate = part(roundedBox(2.35, 2.75, 0.18, 0.12), M.steel);
      backPlate.position.set(0, -0.35, -0.82);
      frameGrp.add(backPlate);

      // Top webbing guide slot bar
      const guideBar = part(roundedBox(1.5, 0.24, 0.55, 0.05), M.dark);
      guideBar.position.set(-SPOOL_R + 0.06, 1.55, 0);
      frameGrp.add(guideBar);

      // Pivot boss for locking pawl (mounted on stationary frame!)
      const pivotPin = part(zCyl(0.11, 0.42, 20), M.dark);
      pivotPin.position.set(PAWL_PIVOT[0], PAWL_PIVOT[1], PAWL_PIVOT[2]);
      frameGrp.add(pivotPin);

      // ---------- 2. Stationary Vertical Webbing Strap (tangential exit, never spins!) ----------
      const strapGrp = new THREE.Group();
      strapGrp.position.set(-SPOOL_R + 0.04, 0.25, 0);
      frameGrp.add(strapGrp);

      const strapBody = part(new THREE.BoxGeometry(0.08, STRAP_H, SPOOL_LEN - 0.16), M.rubber);
      strapBody.position.y = STRAP_H / 2;
      strapGrp.add(strapBody);

      // Moving weave bars along strap face so upward pull / freeze is unmistakable
      const strapMarks = [];
      const markMat = new THREE.LineBasicMaterial({ color: 0x161b26, transparent: true, opacity: 0.7 });
      for (let k = 0; k < 7; k++) {
        const g = new THREE.BufferGeometry().setFromPoints([
          new THREE.Vector3(-0.046, 0, -(SPOOL_LEN - 0.26) / 2),
          new THREE.Vector3(-0.046, 0, (SPOOL_LEN - 0.26) / 2),
        ]);
        const ln = new THREE.Line(g, markMat);
        strapGrp.add(ln);
        strapMarks.push(ln);
      }

      // ---------- 3. Rotating Spool, Uniform Webbing Drum & Ratchet Wheel ----------
      const spoolGrp = new THREE.Group();
      root.add(spoolGrp);

      const shaft = part(zCyl(0.22, 2.55, 24), M.dark);
      spoolGrp.add(shaft);

      // Uniform wound webbing cylinder (NOT a cone!)
      const drum = part(zCyl(SPOOL_R, SPOOL_LEN - 0.1, 36), M.rubber);
      spoolGrp.add(drum);

      // Spool side flanges
      [-SPOOL_LEN / 2, SPOOL_LEN / 2].forEach((z) => {
        const fl = part(zCyl(FLANGE_R, 0.09, 40), M.alloy);
        fl.position.z = z;
        spoolGrp.add(fl);
      });

      // Red timing mark on front flange
      const spoolMark = markLine(0.36, 0.35);
      spoolMark.position.z = SPOOL_LEN / 2 + 0.06;
      spoolGrp.add(spoolMark);

      // Sawtooth steel ratchet wheel (aligned along Z!)
      const ratchet = part(ratchetGeometry(RATCHET_R, 16, 0.22, 0.24, RATCHET_TH, 'z', 1), M.steel);
      ratchet.position.z = RATCHET_Z;
      spoolGrp.add(ratchet);

      // ---------- 4. Centrifugal Clutch (Sudden Jerk Sensor on front of ratchet) ----------
      const clutchGrp = new THREE.Group();
      clutchGrp.position.z = CLUTCH_Z;
      const clutchCarrier = explodable(clutchGrp, [0, 0, 0.95], 1);
      root.add(clutchCarrier);

      const clutchHub = part(zCyl(0.72, 0.14, 32), M.valve);
      clutchGrp.add(clutchHub);

      // Outer stationary sensor cam ring (dashed ink ring showing catch boundary)
      const camRing = inkRingZ(1.04, 0.04, lineMat, 48);
      clutchGrp.add(camRing);

      // Two hinged centrifugal flyweight arms mounted off-center on the hub
      const flyArms = [];
      for (let i = 0; i < 2; i++) {
        const mount = new THREE.Group();
        mount.rotation.z = i * Math.PI;
        const pivot = new THREE.Group();
        pivot.position.set(0.42, 0, 0.1);
        const armMesh = part(roundedBox(0.46, 0.16, 0.12, 0.04), clutchArmMat);
        armMesh.position.set(0.18, 0.04, 0);
        pivot.add(armMesh);
        mount.add(pivot);
        clutchGrp.add(mount);
        flyArms.push(pivot);
      }

      // ---------- 5. Stationary Chassis-Mounted Locking Pawl ----------
      const pawlPivotGrp = new THREE.Group();
      pawlPivotGrp.position.set(PAWL_PIVOT[0], PAWL_PIVOT[1], PAWL_PIVOT[2]);
      const pawlBody = part(pawlGeometry(0.84, 0.22, 0.16, 0.2), pawlMat);
      // Point pawl from bottom-right pivot up-left toward ratchet rim
      pawlBody.rotation.z = Math.PI * 0.78;
      pawlPivotGrp.add(pawlBody);
      frameGrp.add(pawlPivotGrp);

      // Impact lock burst sprite right at ratchet-pawl contact tooth
      const lockFlash = flash(0.001);
      lockFlash.position.set(0.98, -0.58, RATCHET_Z + 0.18);
      root.add(lockFlash);

      // ---------- 6. Vehicle-Sensitive Inertial Pendulum Sensor (below spool) ----------
      const pendGrp = new THREE.Group();
      pendGrp.position.set(0, PEND_Y, 0.55);
      const pendCarrier = explodable(pendGrp, [0, -0.9, 0.3], 1);
      root.add(pendCarrier);

      const cup = part(
        kit.lathe([[0.08, -0.35], [0.46, -0.28], [0.56, 0.08], [0.48, 0.08], [0.38, -0.2], [0.08, -0.26]], 32),
        M.valve
      );
      pendGrp.add(cup);

      const ball = part(new THREE.SphereGeometry(0.28, 28, 18), ballMat);
      ball.position.set(0, 0.02, 0);
      pendGrp.add(ball);

      // Sensor lever cap resting on top of the ball, tilting up to trip pawl linkage
      const sensorLever = new THREE.Group();
      sensorLever.position.set(-0.55, 0.36, 0);
      const leverBeam = part(roundedBox(1.25, 0.1, 0.24, 0.03), M.steel);
      leverBeam.position.set(0.6, 0, 0);
      sensorLever.add(leverBeam);
      // Vertical pushrod linking sensor lever up toward pawl tail
      const pushRod = part(yCyl(0.045, 0.75, 12), M.accent);
      pushRod.position.set(1.15, 0.4, 0.25);
      sensorLever.add(pushRod);
      pendGrp.add(sensorLever);

      // ---------- 7. Retraction Torsion Spiral Spring (rear flank) ----------
      const springGrp = new THREE.Group();
      springGrp.position.z = SPRING_Z;
      const spiral = part(spiralSpringGeometry(0.18, 0.88, 3.8, 0.032), M.copper, { edges: false });
      springGrp.add(spiral);
      const springCarrier = explodable(springGrp, [0, 0, -1.15], 2);
      root.add(springCarrier);

      // ---------- 8. Translucent Hidden-Line Ghost Housing (Stage 0 explode!) ----------
      const housingGrp = new THREE.Group();
      const shellCyl = ghost(zCyl(1.48, 2.25, 40, true));
      shellCyl.position.z = 0.05;
      housingGrp.add(shellCyl);
      const frontCap = part(zCyl(1.48, 0.06, 40), M.glass, { edges: false, outline: false });
      frontCap.position.z = 1.38;
      housingGrp.add(frontCap);
      housingGrp.add(inkRingZ(1.48, 1.38));
      const housingCarrier = explodable(housingGrp, [0, 0.55, 1.35], 0);
      root.add(housingCarrier);

      // ---------- Closed-Form Pose Function (100% driven by theta & state) ----------
      function pose(theta, _dt, s) {
        const phi = s.phi[0];
        const mode = s.mech.mode || 'jerk';
        const locked = isLockMode(s) && phi >= 235;
        const trig = isLockMode(s) ? smooth(150, 235, phi) : 0;

        // 1. Spool, ratchet, clutch rotation & torsion spiral twist
        const angDeg = spoolAngleDeg(phi, s);
        const angRad = -angDeg * D2R; // clockwise payout lifts strap on left edge
        spoolGrp.rotation.z = angRad;
        clutchGrp.rotation.z = angRad;
        spiral.rotation.z = angRad * 0.28;

        // 2. Linear webbing weave motion (stays purely vertical!)
        const travel = (angDeg / 180) * 1.4;
        for (let k = 0; k < strapMarks.length; k++) {
          const yPos = mod((k / strapMarks.length) * STRAP_H + travel, STRAP_H);
          strapMarks[k].position.y = yPos;
        }

        // 3. Centrifugal clutch flyweights expand outward in Sudden Jerk mode
        const clutchSwing = mode === 'jerk' ? trig * 0.58 : (mode === 'normal' ? 0.04 : 0.06);
        flyArms.forEach((pivot) => { pivot.rotation.z = clutchSwing; });
        clutchArmMat.color.copy(baseGoldCol).lerp(mode === 'jerk' ? redCol : ochreCol, mode === 'jerk' ? trig : 0);

        // 4. Inertial pendulum ball rolls up cup & lifts sensor lever in Vehicle Tilt mode
        const tiltAmt = mode === 'tilt' ? trig : 0;
        ball.position.x = tiltAmt * 0.34;
        ball.position.y = 0.02 + tiltAmt * 0.16;
        sensorLever.rotation.z = tiltAmt * 0.28;
        ballMat.color.copy(baseGoldCol).lerp(redCol, tiltAmt);

        // 5. Locking pawl swings inward from clear (+0.08 rad) into ratchet root (-0.28 rad)
        const engage = isLockMode(s) ? smooth(195, 240, phi) : 0;
        pawlPivotGrp.rotation.z = 0.08 - engage * 0.36;
        pawlMat.color.copy(basePawlCol).lerp(redCol, engage);

        // 6. Impact lock burst right as pawl seats (phi 234..258)
        const burst = isLockMode(s) ? Math.sin(clamp01((phi - 232) / 28) * Math.PI) : 0;
        lockFlash.scale.setScalar(0.001 + burst * 0.72);
        lockFlash.material.opacity = burst;

        // 7. Subtle whole-assembly tilt cue in Vehicle Tilt mode
        root.rotation.z = mode === 'tilt' ? -tiltAmt * 14 * D2R : 0;
      }

      return {
        root,
        pose,
        setLayer(key, on) {
          if (key === 'housing') housingCarrier.visible = on;
          if (key === 'spring') springCarrier.visible = on;
        },
        callouts: [
          { n: 1, name: 'Webbing strap', at: (v) => strapBody.localToWorld(v.set(0, 0.9, 0)) },
          { n: 2, name: 'Spool drum', at: (v) => drum.localToWorld(v.set(-0.6, 0.55, 0)) },
          { n: 3, name: 'Ratchet gear', at: (v) => ratchet.localToWorld(v.set(0.95, 0.75, 0)) },
          { n: 4, name: 'Locking pawl', at: (v) => pawlPivotGrp.localToWorld(v.set(-0.35, 0.22, 0)) },
          { n: 5, name: 'Centrifugal clutch', at: (v) => clutchHub.localToWorld(v.set(0.55, 0.25, 0.12)) },
          { n: 6, name: 'Inertial ball cup', at: (v) => ball.localToWorld(v.set(0, -0.05, 0.2)) },
          { n: 7, name: 'Sensor lever', at: (v) => sensorLever.localToWorld(v.set(0.95, 0.15, 0.1)) },
          { n: 8, name: 'Torsion spring', at: (v) => spiral.localToWorld(v.set(-0.65, -0.35, 0)) },
        ],
        readouts: [
          {
            label: 'Active sensor',
            value: ({ s }) => {
              const m = s.mech.mode || 'jerk';
              if (m === 'jerk') return { text: 'Centrifugal clutch', cls: 'on' };
              if (m === 'tilt') return { text: 'Inertial pendulum', cls: 'on' };
              return 'None (normal)';
            },
          },
          {
            label: 'Pawl state',
            value: ({ phi, s }) => {
              if (isLockMode(s) && phi >= 235) return { text: 'LOCKED IN TOOTH', cls: 'hot' };
              if (isLockMode(s) && phi >= 150) return 'Swinging inward';
              return 'Clear';
            },
          },
          {
            label: 'Spool angle',
            value: ({ phi, s }) => `${Math.round(spoolAngleDeg(phi, s))}°`,
          },
          {
            label: 'Strap load',
            value: ({ phi, s }) => {
              const n = Math.round(tensionN(phi, s));
              return n >= 300 ? { text: `${n} N`, cls: 'hot' } : `${n} N`;
            },
          },
        ],
      };
    },
  };
}
