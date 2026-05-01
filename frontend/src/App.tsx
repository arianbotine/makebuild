import { useState } from 'react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { InputPage } from './pages/InputPage';
import { ResultsPage } from './pages/ResultsPage';
import type { GenerationResponse, FormState } from './types';

const queryClient = new QueryClient();

type AppView = 'input' | 'results';

function App() {
  const [view, setView] = useState<AppView>('input');
  const [results, setResults] = useState<GenerationResponse | null>(null);
  const [formState, setFormState] = useState<FormState | null>(null);

  const handleResults = (resp: GenerationResponse, fs: FormState) => {
    setResults(resp);
    setFormState(fs);
    setView('results');
  };

  const handleRefine = (resp: GenerationResponse) => {
    setResults(resp);
  };

  return (
    <QueryClientProvider client={queryClient}>
      {view === 'input' && (
        <InputPage onResults={handleResults} />
      )}
      {view === 'results' && results && formState && (
        <ResultsPage
          response={results}
          formState={formState}
          onBack={() => setView('input')}
          onRefine={handleRefine}
        />
      )}
    </QueryClientProvider>
  );
}

export default App;
