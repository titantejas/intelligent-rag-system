
import SourceCitation from "./SourceCitation";

function ScoreBar({ label, score }) {
    const validScore =
        typeof score === "number" && Number.isFinite(score);

    return (
        <div className="evaluation-metric">
            <div className="evaluation-metric-header">
                <span>{label}</span>
                <strong>
                    {validScore ? `${score.toFixed(1)}%` : "N/A"}
                </strong>
            </div>

            <div className="evaluation-progress-track">
                <div
                    className="evaluation-progress-fill"
                    style={{
                        width: validScore
                            ? `${Math.max(0, Math.min(100, score))}%`
                            : "0%",
                    }}
                />
            </div>
        </div>
    );
}

function AnswerBox({ result, loading }) {

    if (loading) {
        return (
            <section className="answer-section">
                <div className="answer-header">
                    <h2>AI Model Comparison</h2>
                </div>

                <div className="answer-box loading-answer">
                    <div className="spinner"></div>
                    <p>Three AI models are analyzing your documents...</p>
                    <p className="model-loading-text">
                        Llama 3.2 · Qwen 2.5 · Gemma 2
                    </p>
                </div>
            </section>
        );
    }

    if (!result) {
        return (
            <section className="answer-section">
                <div className="answer-header">
                    <h2>AI Model Comparison</h2>
                </div>

                <div className="answer-box empty-answer">
                    <div className="answer-placeholder-icon">AI</div>
                    <p>
                        Ask a question to compare answers from three local AI models.
                    </p>
                </div>
            </section>
        );
    }

    const modelAnswers = result.model_answers || [];

    return (
        <section className="answer-section">

            <div className="answer-header">
                <div>
                    <h2>AI Model Comparison</h2>
                    <p>
                        {result.retrieved_chunks} relevant document chunks retrieved.
                        {" "}All models used the same RAG context.
                    </p>
                </div>
            </div>

            <div className="multi-model-grid">

                {modelAnswers.map((model, index) => {

                    const evaluation = model.evaluation;

                    return (
                        <article
                            className={`model-answer-card model-card-${index + 1}`}
                            key={model.model_id}
                        >

                            {/* Model heading */}
                            <div className="model-card-header">

                                <div>
                                    <h3>{model.model_name}</h3>

                                    <span className="model-id">
                                        {model.model_id}
                                    </span>
                                </div>

                                <span
                                    className={`model-status ${
                                        model.status === "success"
                                            ? "status-success"
                                            : "status-failed"
                                    }`}
                                >
                                    {model.status === "success"
                                        ? "Completed"
                                        : "Failed"}
                                </span>

                            </div>

                            {/* Response time and overall score */}
                            <div className="model-metrics">

                                <div className="model-metric">
                                    <span>Response time</span>
                                    <strong>
                                        {model.response_time_seconds} sec
                                    </strong>
                                </div>

                                <div className="model-metric">
                                    <span>Overall semantic score</span>
                                    <strong>
                                        {evaluation
                                            ? `${evaluation.overall_score.toFixed(1)}%`
                                            : "N/A"}
                                    </strong>
                                </div>

                            </div>

                            {/* Evaluation dashboard */}
                            {evaluation && (
                                <div className="model-evaluation">

                                    <div className="evaluation-heading">
                                        <h4>Semantic Evaluation</h4>
                                        <span className="evaluation-badge">
                                            Estimated
                                        </span>
                                    </div>

                                    <ScoreBar
                                        label="Relevance"
                                        score={evaluation.relevance_score}
                                    />

                                    <ScoreBar
                                        label="Groundedness"
                                        score={evaluation.groundedness_score}
                                    />

                                    <ScoreBar
                                        label="Context Coverage"
                                        score={evaluation.context_coverage_score}
                                    />

                                    <p className="evaluation-disclaimer">
                                        Semantic similarity estimates, not verified factual accuracy.
                                    </p>

                                </div>
                            )}

                            {!evaluation && model.status === "success" && (
                                <div className="evaluation-unavailable">
                                    Evaluation unavailable for this answer.
                                </div>
                            )}

                            {/* Generated answer */}
                            <div className="model-answer-content">

                                <h4>Generated Answer</h4>

                                {model.status === "success" ? (
                                    <p>{model.answer}</p>
                                ) : (
                                    <p className="model-error">
                                        {model.error ||
                                            "Model failed to generate an answer."}
                                    </p>
                                )}

                            </div>

                        </article>
                    );
                })}

            </div>

            {modelAnswers.length === 0 && (
                <div className="answer-box">
                    {result.answer}
                </div>
            )}

            {/* Retrieved document sources */}
            {result.sources?.length > 0 && (

                <div className="sources-container">

                    <h3>Retrieved Document Sources</h3>

                    <div className="sources-list">

                        {result.sources.map((source, index) => (

                            <SourceCitation
                                key={`${source.filename}-${source.page_number}-${source.chunk_index}-${index}`}
                                source={source}
                            />

                        ))}

                    </div>

                </div>

            )}

        </section>
    );
}

export default AnswerBox;
