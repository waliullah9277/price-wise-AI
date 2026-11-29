
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def rank_laptops(
    laptops,
    budget,
    min_ram_gb,
    min_storage_gb,
    preferred_brand=None,
    preferred_processor=None,
    limit=5,
):
    if not laptops:
        return []

    # Step 1: Build buyer preference text
    preferences = " ".join(
        value.strip()
        for value in (preferred_brand, preferred_processor)
        if value and value.strip()
    )

    similarity_scores = [0.0] * len(laptops)

    # Step 2: Calculate text similarity
    if preferences:
        documents = [
            f"{item.brand} {item.brand} {item.model_name} "
            f"{item.processor} {item.processor} "
            f"{item.title} {item.gpu or ''}"
            for item in laptops
        ]

        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2)
        )

        vectors = vectorizer.fit_transform(
            documents + [preferences]
        )

        similarity_scores = cosine_similarity(
            vectors[:-1],
            vectors[-1]
        ).ravel().tolist()

    ranked = []

    # Step 3: Calculate recommendation scores
    for laptop, text_similarity in zip(
        laptops, similarity_scores
    ):
        ram_score = min(
            laptop.ram_gb / (2 * min_ram_gb), 1.0
        )

        storage_score = min(
            laptop.storage_gb / (2 * min_storage_gb),
            1.0
        )

        spec_score = (
            0.5 * ram_score + 0.5 * storage_score
        )

        affordability = max(
            0.0,
            1.0 - float(laptop.asking_price) / float(budget)
        )

        # Weighted content-based ranking
        if preferences:
            score = (
                0.65 * text_similarity
                + 0.30 * spec_score
                + 0.05 * affordability
            )
        else:
            score = (
                0.75 * spec_score
                + 0.25 * affordability
            )

        # Step 4: Generate recommendation reasons
        reasons = [
            f"Within budget (BDT {laptop.asking_price})",
            f"RAM: {laptop.ram_gb} GB",
            f"Storage: {laptop.storage_gb} GB",
        ]

        if (
            preferred_brand
            and laptop.brand.casefold()
            == preferred_brand.strip().casefold()
        ):
            reasons.append("Preferred brand matched")

        if (
            preferred_processor
            and preferred_processor.strip().casefold()
            in laptop.processor.casefold()
        ):
            reasons.append("Preferred processor matched")

        ranked.append({
            "laptop": laptop,
            "match_score": round(
                max(0.0, min(score * 100, 100.0)), 2
            ),
            "reasons": reasons,
        })

    # Step 5: Sort by recommendation score
    ranked.sort(
        key=lambda item: (
            -item["match_score"],
            float(item["laptop"].asking_price),
            item["laptop"].id,
        )
    )

    return ranked[:limit]
