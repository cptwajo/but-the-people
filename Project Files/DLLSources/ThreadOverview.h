#pragma once

// Casual: one thread. Parallel work finishes in a different order on every computer, which is a risk
// for out of sync errors in network games. Define MULTICORE to get the threads back.
//#define MULTICORE


class ThreadOverviewClass
{
	friend struct Threads;
public:
	ThreadOverviewClass() : m_bMultithreaded(false) {}

	inline bool isMultiThreaded() const
	{
#ifdef MULTICORE
		return m_bMultithreaded;
#else
		return false;
#endif
	}

private:
	const bool m_bMultithreaded;
};


extern ThreadOverviewClass ThreadOverview;
