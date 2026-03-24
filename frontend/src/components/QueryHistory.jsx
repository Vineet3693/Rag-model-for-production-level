import React, { useEffect, useState } from 'react';
import { useAuth } from '../hooks/useAuth';
import { getUserQueries } from '../firebase/firestore';

function QueryHistory() {
  const [queries, setQueries] = useState([]);
  const [loading, setLoading] = useState(true);
  const { user } = useAuth();

  useEffect(() => {
    const fetchQueries = async () => {
      if (!user) return;
      try {
        const data = await getUserQueries(user.uid);
        setQueries(data);
      } catch (error) {
        console.error('Error fetching queries:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchQueries();
  }, [user]);

  if (loading) return <div className="p-4">Loading...</div>;

  return (
    <div className="max-w-4xl mx-auto p-4">
      <h2 className="text-2xl font-bold mb-6">Query History</h2>
      
      {queries.length === 0 ? (
        <div className="text-center text-gray-500 py-8">
          No queries yet. Start chatting to see your history!
        </div>
      ) : (
        <div className="space-y-4">
          {queries.map((query) => (
            <div key={query.id} className="bg-white rounded-lg shadow p-4">
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-semibold text-gray-900">{query.query}</h3>
                <span className="text-xs text-gray-500">
                  {query.createdAt?.toDate().toLocaleString()}
                </span>
              </div>
              <p className="text-gray-700 mb-2">{query.answer}</p>
              {query.sources && query.sources.length > 0 && (
                <div className="text-sm text-gray-500">
                  <strong>Sources:</strong>{' '}
                  {query.sources.map((s, i) => (
                    <span key={i} className="mr-2">{s.document}</span>
                  ))}
                </div>
              )}
              <div className="mt-2 text-xs text-gray-400">
                Response time: {query.responseTime}ms
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default QueryHistory;
