function SourceCitation({
    source,
}) {

    return (
        <div className="source-card">

            <div className="source-main">

                <div className="source-icon">
                    PDF
                </div>

                <div>

                    <strong>
                        {source.filename}
                    </strong>

                    <p>
                        Page {source.page_number}
                        {" • "}
                        Chunk {source.chunk_index}
                    </p>

                </div>

            </div>


            <div className="source-score">

                <span>
                    Similarity
                </span>

                <strong>
                    {source.similarity != null
                        ? (
                            source.similarity * 100
                        ).toFixed(1)
                        : "—"}%
                </strong>

            </div>

        </div>
    );
}

export default SourceCitation;