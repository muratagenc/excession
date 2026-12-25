# Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
FROM python:3.12-slim
LABEL org.opencontainers.image.title="excession" \
      org.opencontainers.image.authors="Murat Ahmet Genc" \
      org.opencontainers.image.licenses="Apache-2.0 WITH LLVM-exception" \
      org.opencontainers.image.source="https://github.com/muratagenc/excession"
WORKDIR /opt/excession
COPY excession ./excession
COPY examples ./examples
COPY LICENSE NOTICE AUTHORS.md ./
ENV PYTHONPATH=/opt/excession
RUN printf '%s\n' '#!/bin/sh' 'exec /usr/local/bin/python -m excession "$@"' > /usr/local/bin/exc \
    && chmod 755 /usr/local/bin/exc \
    && exc --version \
    && exc hw --no-save >/dev/null
WORKDIR /work
ENTRYPOINT ["excession"]
CMD ["--help"]
