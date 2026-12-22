import { useState } from "react";


function QueryBox({
    documents,
    onQuery,
    querying,
}) {

    const [question, setQuestion] =
        useState("");

    const [selectedDocument, setSelectedDocument] =
        useState("");


    const handleSubmit = async (event) => {

        event.preventDefault();

        const trimmedQuestion =
            question.trim();

        if (!trimmedQuestion) {
            return;
        }

        await onQuery({
            question: trimmedQuestion,
            document_id:
                selectedDocument || null,
        });
    };


    return (
        <section className="query-section">

            <div className="section-title">

                <div>

                    <h2>
                        Ask Questions
                    </h2>

                    <p>
                        Ask anything about your uploaded
                        documents.
                    </p>

                </div>

            </div>


            <form
                className="query-form"
                onSubmit={handleSubmit}
            >

                <div className="query-controls">

                    <select
                        value={selectedDocument}
                        onChange={(event) =>
                            setSelectedDocument(
                                event.target.value
                            )
                        }
                    >

                        <option value="">
                            Search all documents
                        </option>

                        {documents.map(
                            (document) => (

                                <option
                                    key={
                                        document.document_id
                                    }
                                    value={
                                        document.document_id
                                    }
                                >
                                    {document.filename}
                                </option>

                            )
                        )}

                    </select>

                </div>


                <div className="query-input-row">

                    <textarea
                        value={question}
                        onChange={(event) =>
                            setQuestion(
                                event.target.value
                            )
                        }
                        placeholder="Ask a question about your PDFs..."
                        rows={4}
                        disabled={querying}
                    />

                    <button
                        type="submit"
                        className="primary-button query-button"
                        disabled={
                            querying ||
                            !question.trim() ||
                            documents.length === 0
                        }
                    >

                        {querying
                            ? "Thinking..."
                            : "Ask AI"}

                    </button>

                </div>

            </form>

        </section>
    );
}

export default QueryBox;