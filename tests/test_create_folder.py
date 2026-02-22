import allure
from faker import Faker
import pytest

from api.clients.yandex_client import YandexDiskClient
from helpers.allure_helpers import attach_api_response, attach_validation_result
from tests.conftest import yandex_no_auth_client

fake = Faker()

Faker.seed(12345)

BOUNDARY_NAMES = [
    ("min_length", "a"),
    ("max_length", fake.password(length=255, special_chars=False)),
]


@pytest.mark.xfail(
    reason="Баг: API возвращает 201 вместо 200 при успешном создании папки"
)
@allure.epic("Yandex Disk API")
@allure.feature("Управление папками")
@allure.story("Создание ресурсов")
@allure.title("TC-01: Успешное создание новой папки с валидным токеном")
@allure.description(
    "Проверка создания папки методом PUT и валидация созданного ресурса"
)
@allure.severity(allure.severity_level.BLOCKER)
@allure.tag("positive", "resources", "create")
def test_tc1_create_folder(yandex_client, new_resource_cleanup):

    folder_name = f"Test_folder_{fake.uuid4()}"

    with allure.step(f"Отправить PUT запрос на создание папки  {folder_name}"):
        create_response = yandex_client.create_folder(folder_name)
        attach_api_response(create_response, expected_status=200)

    new_resource_cleanup.append(folder_name)

    with allure.step("Проверить тело ответа и данные"):
        data = create_response.json()
        attach_validation_result("href", folder_name, data.get("href"))

        assert (
            create_response.status_code == 200
        ), f"Ожидался статус 200, получен {create_response.status_code}"

    with allure.step(f"Отправить GET запрос на получение папки {folder_name}"):
        get_response = yandex_client.get_folder_info(folder_name)
        attach_api_response(get_response, expected_status=200)

        result = get_response.json()
        assert (
            result.get("type") == "dir"
        ), f"В ответе некорректный type:{result.get('type')}"
        assert folder_name in get_response.json().get(
            "name"
        ), "В ответе некорректный имя"


@allure.epic("Yandex Disk API")
@allure.feature("Управление папками")
@allure.story("Создание ресурсов")
@allure.title("TC-02: Создание новой папки без авторизацией")
@allure.description(
    "Проверка создания папки методом PUT без передачи токена в заголовке"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("negative", "resources", "create")
def test_tc2_create_folder_no_auth(yandex_no_auth_client):

    folder_name = f"Test_folder_{fake.uuid4()}"

    with allure.step(f"Отправить PUT запрос на создание папки  {folder_name}"):
        create_response = yandex_no_auth_client.create_folder(folder_name)
        attach_api_response(create_response, expected_status=401)

    with allure.step("Проверить тело ответа"):
        data = create_response.json()

        assert (
            create_response.status_code == 401
        ), f"Ожидался статус 401, получен {create_response.status_code}"

        assert "message" in data, f"В ответе отсутствует поле message"
        assert "error" in data, f"В ответе отсутствует поле error"
        assert "description" in data, f"В ответе отсутствует поле description"


@allure.epic("Yandex Disk API")
@allure.feature("Управление папками")
@allure.story("Создание ресурсов")
@allure.title("TC-03: Создание папки с невалидным токеном")
@allure.description(
    "Проверка создания папки методом PUT c передачей невалидного токена в заголовке"
)
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("negative", "resources", "create")
def test_tc3_create_folder_invalid_token():
    with allure.step("Предусловие: Токен: 'invalid_token_123' передаётся в заголовке"):
        invalid_client = YandexDiskClient(token="invalid_token_123")

    folder_name = "InvalidToken_folder"

    with allure.step(f"Отправить PUT запрос на создание папки  {folder_name}"):
        create_response = invalid_client.create_folder(folder_name)
        attach_api_response(create_response, expected_status=401)

    with allure.step("Проверить тело ответа"):
        data = create_response.json()

        assert (
            create_response.status_code == 401
        ), f"Ожидался статус 401, получен {create_response.status_code}"

        assert "message" in data, f"В ответе отсутствует поле message"
        assert "error" in data, f"В ответе отсутствует поле error"
        assert "description" in data, f"В ответе отсутствует поле description"


@pytest.mark.xfail(
    reason="Баг: API возвращает 409 вместо 400 при создании папки по уже существующему пути"
)
@allure.epic("Yandex Disk API")
@allure.feature("Управление папками")
@allure.story("Создание ресурсов")
@allure.title("TC-04: Создание новой папки по уже существующему пути")
@allure.description("Проверка создания папки с уже существующим именем методом PUT")
@allure.severity(allure.severity_level.BLOCKER)
@allure.tag("negative", "resources", "create")
def test_tc4_create_duplicate_folder(yandex_client, folder_factory):
    folder_name = folder_factory()

    with allure.step(f"Отправить PUT запрос на создание папки {folder_name}"):
        create_response = yandex_client.create_folder(folder_name)
        attach_api_response(create_response, expected_status=400)

    with allure.step("Проверить статус 400 и код ошибки"):
        assert (
            create_response.status_code == 400
        ), f"Ожидался статус 400, получен {create_response.status_code}"

        data = create_response.json()

        assert "message" in data, f"В ответе отсутствует поле message"
        assert "error" in data, f"В ответе отсутствует поле error"
        assert "description" in data, f"В ответе отсутствует поле description"


@allure.epic("Yandex Disk API")
@allure.feature("Управление папками")
@allure.story("Создание ресурсов")
@allure.title("TC-05: Создание папки с пустым параметром path")
@allure.description("Проверка создания папки методом PUT с пустым параметром пути")
@allure.severity(allure.severity_level.CRITICAL)
@allure.tag("negative", "resources", "create")
def test_tc5_create_folder_none_name(yandex_client):

    folder_name = ""

    with allure.step(f"Отправить PUT запрос на создание папки с пустым именем"):
        create_response = yandex_client.create_folder(folder_name)
        attach_api_response(create_response, expected_status=400)

    with allure.step("Проверить тело ответа"):
        data = create_response.json()

        assert (
            create_response.status_code == 400
        ), f"Ожидался статус 400, получен {create_response.status_code}"

        assert "message" in data, f"В ответе отсутствует поле message"
        assert "error" in data, f"В ответе отсутствует поле error"
        assert "description" in data, f"В ответе отсутствует поле description"


@pytest.mark.xfail(
    reason="Баг: API возвращает 201 вместо 200 при успешном создании папки"
)
@allure.epic("Yandex Disk API")
@allure.feature("Управление папками")
@allure.story("Создание ресурсов")
@allure.title("TC-06: Граничные значения длины path (параметризованный тест)")
@allure.description(
    "Проверка создания папки методом PUT с граничными значениями длины имени:\n"
    "- 1 символ (min+1)\n"
    "- 255 символов (max длина)"
)
@allure.severity(allure.severity_level.MINOR)
@allure.tag("negative", "resources", "create", "boundary")
@pytest.mark.parametrize(
    "test_case,folder_name",
    BOUNDARY_NAMES,
)
def test_tc6_create_folder_boundary_path(
    yandex_client, new_resource_cleanup, test_case, folder_name
):

    allure.dynamic.title(
        f"TC-06.{test_case}: Создание папки с именем ({len(folder_name)} симв.)"
    )
    allure.dynamic.description(
        f"Тестовый сценарий: {test_case}, длина имени: {len(folder_name)}"
    )

    with allure.step(f"Отправить PUT запрос на создание папки"):
        create_response = yandex_client.create_folder(folder_name)
        attach_api_response(create_response, expected_status=200)

    new_resource_cleanup.append(folder_name)

    with allure.step("Проверить статус ответа и тело"):
        assert (
            create_response.status_code == 200
        ), f"Ожидался статус 200, получен {create_response.status_code}"

        data = create_response.json()
        attach_validation_result("name", folder_name, data.get("name"))


@pytest.mark.xfail(
    reason="Баг: API возвращает 404 вместо 400 при создании папки с путем более 255 символов (за пределами границы)"
)
@allure.epic("Yandex Disk API")
@allure.feature("Управление папками")
@allure.story("Создание ресурсов")
@allure.title("TC-07: Создание папки с path = 256 символов (за пределами границы) ")
@allure.description(
    "Проверка создания папки методом PUT с именем, длина которого превышает верхнюю границу"
)
@allure.severity(allure.severity_level.MINOR)
@allure.tag("negative", "resources", "create")
def test_tc7_create_folder_256_name(yandex_client):

    folder_name = fake.password(length=256, special_chars=False)

    with allure.step(f"Отправить PUT запрос на создание папки с пустым именем"):
        create_response = yandex_client.create_folder(folder_name)
        attach_api_response(create_response, expected_status=400)

    with allure.step("Проверить тело ответа"):
        data = create_response.json()

        assert (
            create_response.status_code == 400
        ), f"Ожидался статус 400, получен {create_response.status_code}"

        assert "message" in data, f"В ответе отсутствует поле message"
        assert "error" in data, f"В ответе отсутствует поле error"
        assert "description" in data, f"В ответе отсутствует поле description"
