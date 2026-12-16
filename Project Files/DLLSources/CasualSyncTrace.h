#pragma once

#ifndef CASUAL_SYNC_TRACE_H
#define CASUAL_SYNC_TRACE_H

// Casual: flight recorder for network games. It keeps the last synced events (random rolls, gold
// changes, network messages, group updates) in memory and writes them to a file as soon as the game
// goes out of sync. The files of two players differ for the first time exactly where the games split.
// It only reads the game state, so it can never cause a difference itself.
namespace CasualSyncTrace
{
	void add(const char* szLabel, int iData1, int iData2 = 0, int iData3 = 0, int iData4 = 0);
	void reset();
	void write();
}

#endif
