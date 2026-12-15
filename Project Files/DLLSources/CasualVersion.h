#pragma once

#ifndef CASUAL_VERSION_H
#define CASUAL_VERSION_H

// Casual: build number of this DLL. Raise it whenever the DLL changes in a way that
// matters for multiplayer. It is mixed into CvGame::calculateSyncChecksum, so a machine
// running a different DLL build shows "Out of Sync" on the first turn instead of hours later.
// Python: CyGame().getCasualBuild() (shown in the Lagebild header).
#define CASUAL_DLL_BUILD 1290

#endif
