#include "CvGameCoreDLL.h"
#include "CasualSyncTrace.h"
#include "CvGameAI.h"
#include "ThreadOverview.h"

namespace
{
	const int LABEL_LENGTH = 40;
	const unsigned int NUM_ENTRIES = 65536; // power of 2, about 4 MB, only allocated in network games

	struct Entry
	{
		int iSlice;
		int aiData[4];
		char szLabel[LABEL_LENGTH];
	};

	std::vector<Entry> g_aEntries;
	unsigned int g_iNext = 0;
	bool g_bWritten = false;
}

void CasualSyncTrace::add(const char* szLabel, int iData1, int iData2, int iData3, int iData4)
{
	const CvGame& kGame = GC.getGameINLINE();
	if (!kGame.isNetworkMultiPlayer() || !GC.isMainThread())
	{
		return;
	}
	if (g_aEntries.empty())
	{
		g_aEntries.resize(NUM_ENTRIES);
	}
	Entry& kEntry = g_aEntries[g_iNext % NUM_ENTRIES];
	++g_iNext;
	kEntry.iSlice = kGame.getTurnSlice();
	kEntry.aiData[0] = iData1;
	kEntry.aiData[1] = iData2;
	kEntry.aiData[2] = iData3;
	kEntry.aiData[3] = iData4;
	strncpy(kEntry.szLabel, szLabel != NULL ? szLabel : "-", LABEL_LENGTH - 1);
	kEntry.szLabel[LABEL_LENGTH - 1] = 0;
}

void CasualSyncTrace::reset()
{
	g_iNext = 0;
	g_bWritten = false;
}

void CasualSyncTrace::write()
{
	// once per loaded game: only the first file shows the cause, the rest are consequences
	if (g_aEntries.empty() || g_iNext == 0 || g_bWritten)
	{
		return;
	}
	g_bWritten = true;
	const CvGame& kGame = GC.getGameINLINE();
	CvString szFile = gDLL->getModName();
	szFile.append(CvString::format("Sync trace player %d slice %d.txt", kGame.getActivePlayer(), kGame.getTurnSlice()));
	FILE* f = fopen(szFile.GetCString(), "w");
	if (f == NULL)
	{
		return;
	}
	const unsigned int iFirst = g_iNext > NUM_ENTRIES ? g_iNext - NUM_ENTRIES : 0;
	for (unsigned int i = iFirst; i < g_iNext; ++i)
	{
		const Entry& kEntry = g_aEntries[i % NUM_ENTRIES];
		fprintf(f, "%d\t%s\t%d\t%d\t%d\t%d\n", kEntry.iSlice, kEntry.szLabel, kEntry.aiData[0], kEntry.aiData[1], kEntry.aiData[2], kEntry.aiData[3]);
	}
	fclose(f);
}
