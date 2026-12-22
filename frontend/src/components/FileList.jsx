function FileList({ documents, onDelete, deletingId }) {
    return (
        <section className="documents-section">
            <div className="section-title">
                <div>
                    <h2>Uploaded Documents</h2>

                    <p>
                        {documents.length} document
                        {documents.length !== 1 ? "s" : ""} available
                    </p>
                </div>
            </div>

            {documents.length === 0 ? (
                <div className="empty-state">
                    <div className="empty-icon">PDF</div>

                    <p>No documents uploaded yet.</p>
                </div>
            ) : (
                <div className="document-list">
                    {documents.map((document) => {
                        const {
                            document_id,
                            filename,
                            page_count,
                            chunk_count,
                            extraction_mode,
                            status,
                        } = document;

                        const isDeleting = deletingId === document_id;

                        const extractionLabel =
                            extraction_mode === "ocr"
                                ? "OCR"
                                : extraction_mode === "mixed"
                                  ? "Text + OCR"
                                  : "Text";

                        return (
                            <div
                                className="document-card"
                                key={document_id}
                            >
                                <div className="document-info">
                                    <div className="pdf-icon">
                                        PDF
                                    </div>

                                    <div>
                                        <h3>{filename}</h3>

                                        <p>
                                            {page_count}{" "}
                                            {page_count === 1
                                                ? "page"
                                                : "pages"}

                                            {" • "}

                                            {chunk_count}{" "}
                                            {chunk_count === 1
                                                ? "chunk"
                                                : "chunks"}

                                            {" • "}

                                            {extractionLabel}
                                        </p>
                                    </div>
                                </div>

                                <div className="document-actions">
                                    <span className="processed-badge">
                                        {status}
                                    </span>

                                    <button
                                        type="button"
                                        className="delete-button"
                                        disabled={isDeleting}
                                        onClick={() =>
                                            onDelete(document_id)
                                        }
                                    >
                                        {isDeleting
                                            ? "Deleting..."
                                            : "Delete"}
                                    </button>
                                </div>
                            </div>
                        );
                    })}
                </div>
            )}
        </section>
    );
}

export default FileList;