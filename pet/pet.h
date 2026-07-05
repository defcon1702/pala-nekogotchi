#pragma once

// Nekogotchi — a small offline virtual-pet cat.
// Entered from the main menu (STATE_CAT). See docs/cat_feature_requirements.md.

void petEnter();    // called once when STATE_CAT is entered: load, age, draw
void petLoop();     // called every loop() iteration while state == STATE_CAT
void petRedraw();   // redraw current view (used e.g. after a battery warning)
