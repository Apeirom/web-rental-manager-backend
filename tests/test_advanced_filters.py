def test_extract_batch_advanced_filters_and_enriched_search(
    auth_client,
    owner_factory,
    tenant_factory,
    real_estate_factory,
    property_factory,
    contract_factory,
    extract_batch_factory,
):
    owner_alpha = owner_factory(name="Proprietario Alpha Unico")
    owner_beta = owner_factory(name="Proprietario Beta Unico")

    tenant_alpha = tenant_factory(name="Inquilino Alpha Unico", document_number="529.982.247-25")
    tenant_beta = tenant_factory(name="Inquilino Beta Unico", document_number="111.444.777-35")

    real_estate_alpha = real_estate_factory(
        name="Imobiliaria Alpha Unica",
        cnpj="04.252.011/0001-10",
        address="Av Alpha 100",
        phone="11911112222",
    )

    property_alpha = property_factory(
        property_name="Edificio Alpha",
        owner_key=owner_alpha["key"],
        address="Rua das Acacias 500",
    )
    property_beta = property_factory(
        property_name="Casa Beta",
        owner_key=owner_beta["key"],
        address="Avenida Paulista 900",
    )

    contract_alpha = contract_factory(
        tenant_key=tenant_alpha["key"],
        property_key=property_alpha["key"],
        real_estate_key=real_estate_alpha["key"],
        room_name="Quarto 101",
    )
    contract_beta = contract_factory(
        tenant_key=tenant_beta["key"],
        property_key=property_beta["key"],
        room_name="Suite 202",
    )

    batch_alpha = extract_batch_factory(
        contract_key=contract_alpha["key"],
        month_ref=4,
        year_ref=2026,
    )
    batch_beta = extract_batch_factory(
        contract_key=contract_beta["key"],
        month_ref=8,
        year_ref=2027,
    )

    res_tenant = auth_client.get("/extract-batches", params={"tenant_name": "Inquilino Alpha"})
    assert res_tenant.status_code == 200
    assert [item["key"] for item in res_tenant.json()["data"]] == [batch_alpha["key"]]

    res_owner = auth_client.get("/extract-batches", params={"owner_name": "Proprietario Alpha"})
    assert res_owner.status_code == 200
    assert [item["key"] for item in res_owner.json()["data"]] == [batch_alpha["key"]]

    res_real_estate = auth_client.get(
        "/extract-batches", params={"real_estate_name": "Imobiliaria Alpha"}
    )
    assert res_real_estate.status_code == 200
    assert [item["key"] for item in res_real_estate.json()["data"]] == [batch_alpha["key"]]

    res_address = auth_client.get(
        "/extract-batches", params={"property_address": "Rua das Acacias"}
    )
    assert res_address.status_code == 200
    assert [item["key"] for item in res_address.json()["data"]] == [batch_alpha["key"]]

    res_room = auth_client.get("/extract-batches", params={"room_name": "Suite 202"})
    assert res_room.status_code == 200
    assert [item["key"] for item in res_room.json()["data"]] == [batch_beta["key"]]

    res_ref = auth_client.get("/extract-batches", params={"month_ref": 4, "year_ref": 2026})
    assert res_ref.status_code == 200
    assert [item["key"] for item in res_ref.json()["data"]] == [batch_alpha["key"]]

    res_search_owner = auth_client.get(
        "/extract-batches", params={"search_term": "Proprietario Beta"}
    )
    assert res_search_owner.status_code == 200
    assert [item["key"] for item in res_search_owner.json()["data"]] == [batch_beta["key"]]

    res_search_address = auth_client.get(
        "/extract-batches", params={"search_term": "Avenida Paulista"}
    )
    assert res_search_address.status_code == 200
    assert [item["key"] for item in res_search_address.json()["data"]] == [batch_beta["key"]]

    res_combined = auth_client.get(
        "/extract-batches",
        params={
            "search_term": "Alpha",
            "property_name": "Edificio Alpha",
            "month_ref": 4,
            "year_ref": 2026,
        },
    )
    assert res_combined.status_code == 200
    assert res_combined.json()["total"] == 1
    assert [item["key"] for item in res_combined.json()["data"]] == [batch_alpha["key"]]


def test_contract_advanced_filters_and_enriched_search(
    auth_client,
    owner_factory,
    tenant_factory,
    real_estate_factory,
    property_factory,
    guarantee_factory,
    contract_factory,
):
    owner_one = owner_factory(name="Dono Contrato Um")
    owner_two = owner_factory(name="Dono Contrato Dois")

    tenant_one = tenant_factory(name="Inquilino Contrato Um", document_number="529.982.247-25")
    tenant_two = tenant_factory(name="Inquilino Contrato Dois", document_number="111.444.777-35")

    real_estate_one = real_estate_factory(
        name="Imobiliaria Contrato Um",
        cnpj="04.252.011/0001-10",
    )

    property_one = property_factory(
        property_name="Residencia Um",
        owner_key=owner_one["key"],
        address="Rua das Flores 111",
    )
    property_two = property_factory(
        property_name="Residencia Dois",
        owner_key=owner_two["key"],
        address="Rua dos Pinheiros 222",
    )

    guarantee_deposit = guarantee_factory(type="deposit", amount=1500.0)
    guarantee_insurance = guarantee_factory(
        type="bail_insurance",
        value=2500.0,
        validity="2028-12-31",
        insurance_company="Porto Seguro",
    )

    contract_one = contract_factory(
        tenant_key=tenant_one["key"],
        property_key=property_one["key"],
        real_estate_key=real_estate_one["key"],
        guarantee_key=guarantee_deposit["key"],
        room_name="Sala A",
    )
    contract_two = contract_factory(
        tenant_key=tenant_two["key"],
        property_key=property_two["key"],
        guarantee_key=guarantee_insurance["key"],
        room_name="Sala B",
    )

    res_owner = auth_client.get("/contracts", params={"owner_name": "Dono Contrato Um"})
    assert res_owner.status_code == 200
    assert [item["key"] for item in res_owner.json()["data"]] == [contract_one["key"]]

    res_address = auth_client.get("/contracts", params={"property_address": "Pinheiros 222"})
    assert res_address.status_code == 200
    assert [item["key"] for item in res_address.json()["data"]] == [contract_two["key"]]

    res_guarantee = auth_client.get("/contracts", params={"guarantee_type": "bail_insurance"})
    assert res_guarantee.status_code == 200
    assert [item["key"] for item in res_guarantee.json()["data"]] == [contract_two["key"]]

    res_search_room = auth_client.get("/contracts", params={"search_term": "Sala B"})
    assert res_search_room.status_code == 200
    assert [item["key"] for item in res_search_room.json()["data"]] == [contract_two["key"]]

    res_search_real_estate = auth_client.get(
        "/contracts", params={"search_term": "Imobiliaria Contrato Um"}
    )
    assert res_search_real_estate.status_code == 200
    assert [item["key"] for item in res_search_real_estate.json()["data"]] == [contract_one["key"]]

    res_combined = auth_client.get(
        "/contracts",
        params={"search_term": "Residencia Um", "property_name": "Residencia Um"},
    )
    assert res_combined.status_code == 200
    assert res_combined.json()["total"] == 1
    assert [item["key"] for item in res_combined.json()["data"]] == [contract_one["key"]]


def test_payment_advanced_filters_range_and_relations(
    auth_client,
    owner_factory,
    tenant_factory,
    real_estate_factory,
    property_factory,
    contract_factory,
    extract_batch_factory,
    payment_factory,
):
    owner_pay = owner_factory(name="Dono Pagamento")
    tenant_pay = tenant_factory(name="Inquilino Pagamento", document_number="529.982.247-25")
    real_estate_pay = real_estate_factory(name="Imobiliaria Pagamento", cnpj="04.252.011/0001-10")
    property_pay = property_factory(
        property_name="Imovel Pagamento",
        owner_key=owner_pay["key"],
        address="Rua do Pagamento 77",
    )
    contract_pay = contract_factory(
        tenant_key=tenant_pay["key"],
        property_key=property_pay["key"],
        real_estate_key=real_estate_pay["key"],
    )
    batch_pay = extract_batch_factory(contract_key=contract_pay["key"], month_ref=2, year_ref=2026)

    linked_payment = payment_factory(
        payment_date="2026-02-15",
        amount=1800.00,
        extract_batch_key=batch_pay["key"],
        link=True,
    )
    unlinked_low = payment_factory(payment_date="2026-02-10", amount=500.00)
    unlinked_high = payment_factory(payment_date="2026-02-20", amount=4200.00)

    res_range = auth_client.get("/payments", params={"min_amount": 1000.0, "max_amount": 2500.0})
    assert res_range.status_code == 200
    keys_range = [item["key"] for item in res_range.json()["data"]]
    assert linked_payment["key"] in keys_range
    assert unlinked_low["key"] not in keys_range
    assert unlinked_high["key"] not in keys_range

    res_owner = auth_client.get("/payments", params={"owner_name": "Dono Pagamento"})
    assert res_owner.status_code == 200
    assert [item["key"] for item in res_owner.json()["data"]] == [linked_payment["key"]]

    res_tenant = auth_client.get("/payments", params={"tenant_name": "Inquilino Pagamento"})
    assert res_tenant.status_code == 200
    assert [item["key"] for item in res_tenant.json()["data"]] == [linked_payment["key"]]

    res_real_estate = auth_client.get(
        "/payments", params={"real_estate_name": "Imobiliaria Pagamento"}
    )
    assert res_real_estate.status_code == 200
    assert [item["key"] for item in res_real_estate.json()["data"]] == [linked_payment["key"]]

    res_address = auth_client.get("/payments", params={"property_address": "Rua do Pagamento"})
    assert res_address.status_code == 200
    assert [item["key"] for item in res_address.json()["data"]] == [linked_payment["key"]]


def test_property_tenant_owner_real_estate_and_guarantee_filters(
    auth_client,
    owner_factory,
    tenant_factory,
    real_estate_factory,
    property_factory,
    guarantee_factory,
    contract_factory,
):
    owner_item = owner_factory(name="Proprietario Filtro", document_number="529.982.247-25")
    tenant_item = tenant_factory(name="Inquilino Filtro", document_number="111.444.777-35")
    real_estate_item = real_estate_factory(
        name="Imobiliaria Filtro",
        cnpj="04.252.011/0001-10",
        address="Av Brasil 450",
        phone="11988887777",
    )
    property_item = property_factory(
        property_name="Apartamento Filtro",
        owner_key=owner_item["key"],
        address="Alameda Santos 320",
    )
    contract_factory(
        tenant_key=tenant_item["key"],
        property_key=property_item["key"],
        real_estate_key=real_estate_item["key"],
    )

    guarantor_item = guarantee_factory(
        type="guarantor",
        name="Fiador Especial",
        document_number="987.654.321-00",
    )
    insurance_item = guarantee_factory(
        type="bail_insurance",
        value=3000.0,
        validity="2029-01-01",
        insurance_company="Tokio Marine",
    )

    res_prop_addr = auth_client.get("/properties", params={"address": "Alameda Santos"})
    assert res_prop_addr.status_code == 200
    assert [item["key"] for item in res_prop_addr.json()["data"]] == [property_item["key"]]

    res_prop_search = auth_client.get("/properties", params={"search_term": "Santos 320"})
    assert res_prop_search.status_code == 200
    assert [item["key"] for item in res_prop_search.json()["data"]] == [property_item["key"]]

    res_tenant_prop = auth_client.get("/tenants", params={"property_name": "Apartamento Filtro"})
    assert res_tenant_prop.status_code == 200
    assert [item["key"] for item in res_tenant_prop.json()["data"]] == [tenant_item["key"]]

    res_tenant_addr = auth_client.get("/tenants", params={"property_address": "Alameda Santos"})
    assert res_tenant_addr.status_code == 200
    assert [item["key"] for item in res_tenant_addr.json()["data"]] == [tenant_item["key"]]

    res_owner_doc = auth_client.get(
        "/owners",
        params={"name": "Proprietario Filtro", "document_number": "529.982"},
    )
    assert res_owner_doc.status_code == 200
    assert [item["key"] for item in res_owner_doc.json()["data"]] == [owner_item["key"]]

    res_owner_prop = auth_client.get("/owners", params={"property_address": "Alameda Santos"})
    assert res_owner_prop.status_code == 200
    assert [item["key"] for item in res_owner_prop.json()["data"]] == [owner_item["key"]]

    res_re = auth_client.get("/real-estates", params={"address": "Av Brasil", "phone": "98888"})
    assert res_re.status_code == 200
    assert [item["key"] for item in res_re.json()["data"]] == [real_estate_item["key"]]

    res_guarantor = auth_client.get(
        "/guarantees",
        params={"guarantor_name": "Fiador Especial", "guarantor_document_number": "987.654"},
    )
    assert res_guarantor.status_code == 200
    assert [item["key"] for item in res_guarantor.json()["data"]] == [guarantor_item["key"]]

    res_insurance = auth_client.get("/guarantees", params={"insurance_company": "Tokio"})
    assert res_insurance.status_code == 200
    assert [item["key"] for item in res_insurance.json()["data"]] == [insurance_item["key"]]
